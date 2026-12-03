import datetime
import secrets

from odoo import http
from odoo.exceptions import AccessDenied
from odoo.http import request

AUTH_PREFIX = "/api/v1/auth"
API_KEY_LIFETIME = datetime.timedelta(hours=8)
API_KEY_NAME = "Client"


class AuthController(http.Controller):
  """
  Shared login for client apps: checks login/password like Odoo's web login, then issues a
  short-lived Odoo API key that the client sends as "Authorization: bearer" to JSON-2 and /api/v1.
  Only internal users may log in. Expired keys are removed by Odoo's autovacuum (res.users.apikeys._gc_user_apikeys).
  """

  def _error_response(self, message: str, status: int):
    return request.make_json_response({"message": message}, status=status)

  @http.route(f"{AUTH_PREFIX}/login", type="http", auth="none", methods=["POST"], csrf=False, save_session=False)
  def login(self, **kwargs):
    if not request.db:
      return self._error_response("Thiếu header X-Odoo-Database", 400)

    try:
      body: dict = request.get_json_data()
    except ValueError:
      return self._error_response("Body phải là JSON", 400)

    login: str = body.get("login")
    password: str = body.get("password")
    if not login or not password:
      return self._error_response("Nhập tài khoản và mật khẩu", 400)

    credential: dict = {"type": "password", "login": login, "password": password}
    user_agent_env: dict = {
      "interactive": True,
      "base_location": request.httprequest.url_root.rstrip("/"),
      "HTTP_HOST": request.httprequest.environ["HTTP_HOST"],
      "REMOTE_ADDR": request.httprequest.environ["REMOTE_ADDR"],
    }
    env = request.env(user=None, su=False)

    try:
      auth_info: dict = env["res.users"].authenticate(credential, user_agent_env)
    except AccessDenied:
      return self._error_response("Sai tài khoản hoặc mật khẩu", 401)

    # Run as the authenticated user, not sudo
    user = env(user=auth_info["uid"])["res.users"].browse(auth_info["uid"])

    if auth_info.get("mfa") != "skip" and user._mfa_url():
      return self._error_response("Tài khoản đang bật xác thực 2 lớp, client chưa hỗ trợ đăng nhập", 403)

    if not user._is_internal():
      return self._error_response("Chỉ người dùng nội bộ được đăng nhập client", 403)

    session_id: str = secrets.token_hex(6)
    expires_at = datetime.datetime.now() + API_KEY_LIFETIME
    api_key: str = user.env["res.users.apikeys"]._generate(None, f"{API_KEY_NAME} · {session_id}", expires_at)

    return request.make_json_response({
      "api_key": api_key,
      "session_id": session_id,
      "expires_at": expires_at.isoformat(timespec="seconds") + "Z",
      "user": {"id": user.id, "name": user.name, "login": user.login},
    })

  @http.route(f"{AUTH_PREFIX}/logout", type="http", auth="bearer", methods=["POST"], csrf=False, save_session=False)
  def logout(self, **kwargs):
    """ Revoke the API key issued at login (identified by session_id), only among the caller's own keys """
    try:
      session_id: str = request.get_json_data().get("session_id")
    except ValueError:
      session_id = None

    if session_id:
      api_keys = request.env["res.users.apikeys"].search([
        ("user_id", "=", request.env.uid),
        ("name", "=", f"{API_KEY_NAME} · {session_id}"),
      ])
      api_keys._remove()

    return request.make_json_response({"success": True})

  @http.route(f"{AUTH_PREFIX}/me", type="http", auth="bearer", methods=["GET"], readonly=True, save_session=False)
  def me(self, **kwargs):
    user = request.env.user
    return request.make_json_response({"id": user.id, "name": user.name, "login": user.login})
