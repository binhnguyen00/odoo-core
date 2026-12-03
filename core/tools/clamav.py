"""Quét mã độc nội dung tệp bằng ClamAV daemon (clamd) qua socket mạng.

Module thuần Python, không phụ thuộc HTTP hay model. Các module khác tự quyết định
cách xử lý kết quả (ví dụ: map sang mã HTTP, chặn lưu tệp, hoặc bỏ qua theo chính sách).
"""

import logging

try:
  import pyclamd
except ImportError:  # pragma: no cover - kiểm tra lúc chạy
  pyclamd = None

_logger = logging.getLogger(__name__)


class ScanError(Exception):
  """Lớp cha của mọi lỗi quét ClamAV."""


class VirusDetected(ScanError):
  """ClamAV phát hiện mã độc trong nội dung tệp."""

  def __init__(self, virus_name: str):
    super().__init__(virus_name)
    self.virus_name: str = virus_name


class ScanUnavailable(ScanError):
  """Không thể hoàn tất quét. Lớp cha của các lỗi cụ thể bên dưới."""


class ScanConnectionError(ScanUnavailable):
  """Không kết nối được daemon hoặc daemon không phản hồi ping."""


class ScanBufferTooLong(ScanUnavailable):
  """Tệp vượt quá giới hạn StreamMaxLength của daemon."""


class ScanFailed(ScanUnavailable):
  """Lỗi không xác định hoặc daemon trả về trạng thái không phải FOUND/OK."""


def scan_binary(binary: bytes, host: str, port: int, timeout: int) -> None:
  """Quét ``binary``. Trả về ``None`` nếu sạch; ``raise`` ``VirusDetected`` hoặc ``ScanUnavailable``."""
  if pyclamd is None:
    raise ScanFailed("Thư viện pyclamd chưa được cài đặt.")

  try:
    client = pyclamd.ClamdNetworkSocket(host=host, port=port, timeout=timeout)
    if not client.ping():
      raise ScanConnectionError(f"ClamAV tại {host}:{port} không phản hồi lệnh ping.")
    result = client.scan_stream(binary)
  except ScanError:
    raise
  except pyclamd.BufferTooLongError as error:
    raise ScanBufferTooLong(str(error)) from error
  except (pyclamd.ConnectionError, ConnectionError, OSError) as error:
    raise ScanConnectionError(f"Không kết nối được ClamAV {host}:{port}: {error}") from error
  except Exception as error:  # noqa: BLE001 - lỗi bất thường đều coi là không quét được
    _logger.exception("Lỗi không xác định khi quét ClamAV")
    raise ScanFailed(str(error)) from error

  if not result:
    return
  status, virus_name = result.get("stream", ("ERROR", "Unknown"))
  if status == "FOUND":
    raise VirusDetected(virus_name)
  # Trạng thái khác (ví dụ ERROR) không được coi là sạch.
  raise ScanFailed(f"ClamAV trả về trạng thái {status}: {virus_name}")
