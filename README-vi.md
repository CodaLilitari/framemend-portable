# FrameMend Portable

> **v0.1.1 — chỉ chuyển tài khoản:** kho chuẩn là [CodaLilitari](https://github.com/CodaLilitari)/[framemend-portable](https://github.com/CodaLilitari/framemend-portable).
> Theo người duy trì, cả hai tài khoản GitHub đều bị hạn chế. Các liên kết bên dưới chỉ xác định tệp dự kiến phát hành, không chứng minh đã xuất bản hoặc có thể truy cập công khai.
> Các gói hiện có không tự chuyển tài khoản. Giải nén ZIP đã xác minh vào thư mục mới và giữ bản cài cũ; xem [chuyển đổi thủ công](docs/account-migration.md). Gói được cung cấp cục bộ có thể cài đặt mà không phụ thuộc vào truy cập GitHub công khai, nhưng tải thành phần khi chạy lần đầu vẫn cần mạng.
> Mã xử lý và các phần phụ thuộc không thay đổi. Bằng chứng v0.1.0 và ảnh RC.14 là dữ liệu lịch sử; không tuyên bố đã có thử nghiệm GPU mới.
> [FrameMend-Portable-Windows-CUDA-v0.1.1.zip](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip) · [SHA-256](https://github.com/CodaLilitari/framemend-portable/releases/download/windows-cuda-v0.1.1/FrameMend-Portable-Windows-CUDA-v0.1.1.zip.sha256)

> **Thông báo sửa đổi:** README này được sửa đổi từ
> [linkedlist771/SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner)
> trong fork FrameMend Portable; xem [CHANGELOG.md](CHANGELOG.md).

**Trình xóa hình mờ Sora cho Windows — một fork portable độc lập, được tối ưu hóa cho GPU
NVIDIA GeForce RTX với tăng tốc CUDA và khả năng làm sạch theo thời gian mở rộng.**

> **Định danh bản phát hành ổn định v0.1.1:** thẻ phát hành là `windows-cuda-v0.1.1`, với
> `FrameMend-Portable-Windows-CUDA-v0.1.1.zip` và tập tin `.zip.sha256` lân cận của nó
> là các tệp nhị phân công khai duy nhất đủ điều kiện. Khi có sẵn, hãy tải đúng những tệp mang
> tên đó từ [trang Releases](https://github.com/CodaLilitari/framemend-portable/releases);
> không dùng các kho mã nguồn do GitHub tự động tạo làm ứng dụng portable.
> Tài liệu này không tự chứng minh rằng một tệp hiện đang có sẵn; hãy kiểm tra bản ghi phát
> hành bất biến và tổng kiểm tra trên trang Releases.
> Bằng chứng có giới hạn của v0.1.0 được ghi trong [ghi chú phát hành](docs/release-notes/windows-cuda-v0.1.0.md);
> nội dung này không tạo ra bảo đảm chung cho mọi phần cứng, mức ổn định, khả năng tương thích
> hoặc chất lượng hình ảnh.
> **Cảnh báo kỹ thuật về giấy phép:** Danh mục 20 thành phần của v0.1.0 ghi nhận 9 mục đã xác
> minh và 11 mục chưa xác minh, gồm trọng số bộ dò, trọng số PCM và phát hiện đang còn hiệu
> lực về mã nguồn dẫn xuất từ E2FGVI/FuseFormer. Đây không phải tư vấn pháp lý và bản dựng
> này không được trình bày là đã hoàn tất mọi vấn đề giấy phép. Việc xác nhận cảnh báo chỉ
> ghi nhận rằng cảnh báo đã được xem xét; không tạo quyền, không khắc phục vấn đề giấy phép
> và không cấp thêm quyền.
>
[English](README.md) | [Русский](README-ru.md) | [Українська](README-uk.md) |
[Deutsch](README-de.md) | [Chahta Anumpa](README-cho.md) |
[简体中文](README-zh.md) | [繁體中文](README-zh-Hant.md) |
[日本語](README-ja.md) | [한국어](README-ko.md) |
[Español — Latinoamérica](README-es-419.md) |
[Português — Brasil](README-pt-BR.md) | [Français](README-fr.md) |
[ไทย](README-th.md) | **Tiếng Việt**

**Tài liệu:** [Hướng dẫn đầy đủ cho người dùng Windows](docs/windows-user-guide.md) ·
[Khởi động nhanh bằng hình ảnh trên Windows](docs/windows-quick-start.md) ·
[Hướng dẫn portable một lần bấm chi tiết](one-click-portable.md) ·
[Tham chiếu CLI](docs/cli-reference.md) ·
[Giao diện mã nguồn, Python và Web](docs/developer-guide.md) ·
[Ghi chú phát hành v0.1.0](docs/release-notes/windows-cuda-v0.1.0.md)

> **Thông báo về fork độc lập:** FrameMend Portable là một fork độc lập của
> [SoraWatermarkCleaner](https://github.com/linkedlist771/SoraWatermarkCleaner), được tạo ra
> bởi **linkedlist771** và được phân phối theo Apache-2.0.
> Dự án không liên kết với và không được linkedlist771, OpenAI hoặc NVIDIA chứng thực.
> Khả năng portable trên Windows của fork này, cấu hình CUDA cho dòng RTX 50, hàng đợi theo
> lô, bốn công cụ làm sạch, xử lý theo thời gian nâng cao có giới hạn theo cảnh/đường đi,
> làm sạch NVIDIA VFX và Video Super Resolution tùy chọn, đường NVENC, phục hồi lô bị gián
> đoạn và cơ chế bảo toàn nguồn được phát triển bởi **Andrei Pemberton**
> ([@andreipemberton](https://github.com/andreipemberton)) trong sự hợp tác với **Coda Lilitari**,
> một cộng tác viên lập trình AI.
> Kho lưu trữ và phát hành fork FrameMend được duy trì và xuất bản bởi Andrei Pemberton.

FrameMend Portable phát hiện hình mờ Sora di chuyển bằng mô hình YOLO và tái tạo vùng được
phát hiện. Chỉ dùng công cụ với video bạn sở hữu hoặc được phép sửa đổi.

Lịch sử phát triển fork được theo dõi trong [CHANGELOG.md](CHANGELOG.md).

**Mô tả dự án:** FrameMend Portable là trình xóa hình mờ Sora độc lập, portable trên Windows,
có xử lý nhiều tệp theo lô, đầu ra sạch riêng lẻ, LaMa, E2FGVI-HQ, ProPainter,
DiffuEraser thử nghiệm, hồ sơ đầu ra NVENC bảo toàn nguồn và bản chính không mất dữ liệu,
tùy chọn làm sạch NVIDIA VFX cùng độ phân giải và nâng độ phân giải, tinh chỉnh CUDA cho dòng
RTX 50, làm sạch theo thời gian mở rộng, phục hồi lô bị gián đoạn theo cách thủ công và
mười bốn ngôn ngữ giao diện Web có thể chọn.
CUDA là bắt buộc cho mọi công cụ xử lý theo thời gian và NVIDIA VFX; LaMa có phương án CPU
chậm hơn. Được phát triển bởi Andrei Pemberton cùng cộng tác viên AI Coda Lilitari.

<table>
  <tr>
    <td width="50%">
      <h3 align="center">Watermark removed</h3>
      <video src="https://github.com/user-attachments/assets/8cdc075e-7d15-4d04-8fa2-53dd287e5f4c" width="100%"></video>
    </td>
    <td width="50%">
      <h3 align="center">Original</h3>
      <video src="https://github.com/user-attachments/assets/4f032fc7-97da-471b-9a54-9de2a434fa57" width="100%"></video>
    </td>
  </tr>
</table>

## Những cải tiến của fork này

- Trình khởi chạy Windows tự chuẩn bị môi trường, không phụ thuộc vị trí cài đặt
- Bố cục portable hỗ trợ cập nhật. v0.1.1 là ranh giới hiện tại cho một lần cài mới thủ công
  tại `C:\FM`: các gói RC.12/RC.13 bất biến dùng bộ phân tích bản phát hành và quy ước thư
  mục gốc của tệp lưu trữ không tương thích. Các bản cập nhật theo lược đồ 2 sau v0.1.1 chỉ
  được đề xuất khi khởi động giao diện Web và chỉ được áp dụng khi metadata phát
  hành GitHub bất biến, bản tóm lược chính xác của ZIP, danh mục tệp được quản lý và dấu xác
  nhận cuối cùng `launcher.dat` đều khớp
- Môi trường CPython 3.13.15 riêng và FFmpeg được giữ trong thư mục đã giải nén
- PyTorch 2.13.0 và TorchVision 0.28.0 với CUDA 13.0, hỗ trợ gốc cho dòng RTX 50 (`sm_120`)
- Bản cập nhật bảo mật đồng bộ cho pip 26.2.1, Gradio 6.25.0, FastAPI 0.141.1,
  Starlette 1.6.0, Pillow 12.3.0 và Requests 2.34.2, cùng bản sửa xác minh đường dẫn checkpoint
  phân mảnh của Diffusers 0.40.0; giữ Transformers 5.14.1 đã kiểm thử và bản dựng FFmpeg ổn
  định `n8.1.2-34-g9b6c8969e0`
- Thử nghiệm DiffuEraser có giới hạn được mô tả bên dưới đã được lặp lại với Diffusers 0.40.0:
  phép thử CUDA tổng hợp 22×264×264 đã đạt trên RTX 5070 Ti và các pixel ngoài mặt nạ khớp
  hoàn toàn. Đây chỉ là bằng chứng cho phép thử giới hạn đó trong môi trường cuối, không phải
  là phép xác minh đại diện cho video thực
- Chọn nhiều video qua hộp thoại, thêm nhiều lượt chọn và kéo thả
- Công tắc độc lập **Xóa hình mờ**, Denoise và Deblur NVIDIA tùy chọn ở cùng độ phân giải,
  cùng tùy chọn nâng độ phân giải. Có thể chỉ làm sạch, chỉ nâng độ phân giải hoặc chạy mọi
  chuỗi được hỗ trợ mà không xóa hình mờ; chỉ lô có mọi giai đoạn đều tắt mới bị từ chối
- Denoise và Deblur có thể bật riêng hoặc cùng nhau. Chuỗi nâng cao chạy
  Denoise → Deblur → Upscale và cảnh báo về nguy cơ mất kết cấu, quầng sáng, artefact dạng
  vòng và xử lý quá mức
- CLI và API xử lý lô Python được hỗ trợ bởi cùng dịch vụ `framemend.pipeline` với giao diện
  Web, gồm xử lý, phục hồi, chẩn đoán, chuẩn bị mô hình, kiểm tra giấy phép và hủy
- Mười bốn ngôn ngữ giao diện Web có thể chọn; tiếng Anh luôn là mặc định
- Bốn công cụ làm sạch: LaMa nhanh, E2FGVI-HQ, ProPainter tùy chọn và DiffuEraser thử nghiệm
- Unblend, công cụ riêng cho video của chính bạn: tính lại hình ảnh bên dưới một hình mờ
  đã đo duy nhất và từ chối mọi hình mờ khác
- Denoise và/hoặc Deblur NVIDIA VFX tùy chọn ở độ phân giải nguồn, tiếp theo là Video Super
  Resolution tùy chọn với một lần mã hóa cuối. Bản chính `*_clean` ở độ phân giải gốc được giữ
  mặc định; tùy chọn nâng cao hiển thị chỉ bỏ bản do chương trình tạo sau khi kết quả NVIDIA
  nối chuỗi được xác minh và một lần xác minh mạnh mới xác nhận bản chính không thay đổi.
  Bản chính do người dùng thay thế hoặc chỉnh sửa luôn được giữ lại
- Cắt cửa sổ suy luận theo thời gian tại các chuyển cảnh gắt và bước nhảy quỹ đạo hình mờ,
  tránh trộn các cảnh hoặc vị trí hình mờ không liên quan trong cùng cửa sổ mô hình
- Ba mức mặt nạ Bảo thủ, Tiêu chuẩn và Rộng hơn, với làm mượt hộp theo từng cảnh đã xác minh
  và phục hồi khoảng trống có giới hạn
- Hồ sơ đầu ra Cân bằng, H.264 chất lượng cao và bản chính FFV1 không mất dữ liệu, có tăng tốc
  NVENC và tự động chuyển sang x264 khi cần
- Chuyển tiếp chính xác, không mã hóa lại khi không phát hiện hình mờ
- Sao chép bit-for-bit âm thanh tương thích, chỉ dùng AAC chất lượng cao như phương án tương thích
- Giữ tốc độ khung hình, thẻ màu, metadata container và chương khi định dạng đầu ra cho phép
- Bộ phụ thuộc Windows đầy đủ được khóa bằng hash, xác minh SHA-256 và cài đặt nguyên tử cho
  Python, pip, FFmpeg cùng ba tệp mô hình
- Tệp runtime Microsoft C++ cục bộ trong ứng dụng để PyTorch không phụ thuộc Visual C++
  Redistributable đã cài trên hệ thống
- Cache, mô hình, tệp tạm, nhật ký và đầu ra cục bộ, không phụ thuộc AppData hoặc cache Torch
  của nhà phát triển
- Phục hồi ghép âm thanh, bảo toàn video đã làm sạch thành công
- Manifest `batch_state.json` được ghi nguyên tử và bảng **Phục hồi lô bị gián đoạn** được bản
  địa hóa, luôn yêu cầu thao tác thủ công; bảng xác minh lại tệp đã hoàn tất và chỉ thử lại
  công việc đang chờ hoặc bị gián đoạn. Schema 3 thêm bản tóm lược mạnh của nguồn và vẫn đọc
  được manifest schema 1/2 mà không bỏ kết quả đã hoàn tất. Kiểm tra hẹp cho cache Gradio cũ
  có thể xác nhận thay đổi chỉ ở timestamp mà không nới lỏng từ chối theo đường dẫn, kích thước
  hoặc nội dung đã đổi
- Xác minh phục hồi và lỗi có giới hạn đều hiển thị; khóa một lượt chạy phía máy chủ ngăn yêu
  cầu tiếp tục trùng lặp; giao diện Web chỉ công bố đầu ra mới hoàn tất trong lần tiếp tục hiện tại
- Gradio mặc định chỉ lắng nghe cục bộ tại `127.0.0.1`

## Yêu cầu CUDA — hãy đọc trước

| Chế độ | Yêu cầu | Các ghi chú |
|---|---|---|
| **LaMa (nhanh)** | Khuyến nghị NVIDIA CUDA, không bắt buộc | Có phương án CPU chậm hơn nhiều |
| **E2FGVI-HQ (chất lượng theo thời gian)** | **Bắt buộc GPU NVIDIA với driver CUDA hoạt động** | Tùy chọn theo thời gian đã ổn định; mô hình tải theo nhu cầu |
| **ProPainter (chất lượng cao)** | **Bắt buộc NVIDIA CUDA** | Gói mô hình phi thương mại tùy chọn khoảng 0,19 GiB |
| **DiffuEraser (thử nghiệm)** | **Bắt buộc NVIDIA CUDA** | Thêm khoảng 8,86 GiB sau ProPainter; cực kỳ chậm; phép thử CUDA tổng hợp có giới hạn 22×264×264 đã đạt trên RTX 5070 Ti nhưng không phải xác minh đại diện cho video thực |
| **Unblend (hình mờ đã đo của chính bạn)** | Khuyến nghị NVIDIA CUDA, không bắt buộc | Cần hồ sơ hình mờ riêng tư mà FrameMend không kèm theo |
| **NVIDIA Denoise/Deblur và Video Super Resolution (tùy chọn)** | **Bắt buộc NVIDIA CUDA** | NVIDIA VFX 0.1.0.1 được cố định; lần đầu phải chấp nhận điều khoản NVIDIA và tải khoảng 468 MiB |
| **Đầu ra chất lượng cao** | Khuyến nghị GPU và driver NVIDIA tương thích | NVENC P7/CQ16; tự động chuyển sang x264 |
| **Bản chính không mất dữ liệu** | Có sẵn bộ mã hóa FFV1 bằng CPU | MKV rất lớn; dành cho lưu trữ hoặc chỉnh sửa |

Bootstrap cố định thời gian chạy tại **PyTorch 2.13.0+cu130** và TorchVision 0.28.0+cu130,
với hỗ trợ gốc `sm_120`.
Người dùng không cần cài CUDA Toolkit, Python hệ thống, Git, FFmpeg hoặc sửa đổi
`PATH`. Họ cần một trình điều khiển hiển thị NVIDIA hiện tại cho chế độ CUDA.
Không cài các phụ thuộc của dự án gốc cho backend tùy chọn vào môi trường này: DiffuEraser
cố định một bản Torch cũ hơn, làm mất đường chạy RTX 50 series đã
được chứng minh.

Thời gian chạy riêng tư được cập nhật sử dụng **CPython 3.13.15** và **pip 26.2.1**.
Gradio 6.25.0, FastAPI 0.141.1, Starlette 1.6.0, Pillow 12.3.0, và Requests 2.34.2 thay thế
bộ sưu tập Web / runtime trước đó.
Trong quá trình dựng lại môi trường đã xác minh, trình khởi chạy giữ một seed hash hợp lệ của
cache tải lên Gradio để phục hồi lô bị gián đoạn vẫn có thể xác thực các tệp cache tương thích;
điều này không nới lỏng việc xác minh nội dung nguồn.

## Sử dụng bản portable trên Windows bằng một lần bấm

### Yêu cầu

- 64 bit Windows 10 22H2 hoặc Windows 11
- Kết nối Internet khi khởi động lần đầu
- Một thư mục có thể viết được
- Một trình điều khiển NVIDIA hiện tại cho E2FGVI-HQ (và để xử lý nhanh LaMa/NVENC)

### Bắt đầu

1. Kiểm tra v0.1.1 trên trang Releases, sau đó tải gói khởi động
   `FrameMend-Portable-Windows-CUDA-v0.1.1.zip`
   và tệp `.zip.sha256` liền kề.
2. Giải nén toàn bộ ZIP để ứng dụng nằm tại **`C:\FM`**.
3. Nhấp hai lần **`C:\FM\run.bat`**.
4. Giữ cửa sổ khởi động đầu tiên mở trong lúc môi trường riêng được chuẩn bị.
5. Ứng dụng mở trong trình duyệt; chọn một video hoặc cả lô trong cùng một hàng đợi.

ZIP chứa một thư mục cấp trên ngắn có tên là `FM`. Đừng chạy ứng dụng từ bên trong ZIP.
`C:\FM`, kết hợp với tên staging ngắn và xử lý va chạm an toàn, tránh các giới hạn đường dẫn
đã biết của thành phần bên thứ ba mà không cần bật chính sách đường dẫn dài cho toàn Windows.
Các thư mục lô tự động mới dùng `b_YYYYMMDD_HHMMSS_xxxxxx`; đường dẫn đầu ra và tải lên được
giới hạn trong 220 đơn vị UTF-16 trên Windows mà không đổi tên
hoặc sửa đổi các video nguồn.

ZIP khởi động nhỏ cố ý không chứa môi trường nhiều gigabyte và trọng số mô hình.
Lần khởi chạy đầu tải các gói **CPython 3.13.15** và **pip 26.2.1** đã xác minh, các wheel
**PyTorch 2.13.0+cu130** và TorchVision 0.28.0+cu130 được khóa bằng hash, cùng FFmpeg đã cố
định `n8.1.2-34-g9b6c8969e0`.
Các gói máy dò và mô hình làm sạch vẫn được yêu cầu, được kiểm tra theo kích thước chính xác
và SHA-256, rồi lưu trong thư mục portable. NVIDIA VFX cũng không nằm trong ZIP.
Sau khi chấp nhận rõ ràng các điều khoản riêng của NVIDIA, việc chọn hậu xử lý sẽ tải và xác
minh wheel chính thức `nvidia-vfx` 0.1.0.1 đã cố định (tải khoảng **468 MiB**, cài đặt
**793 MiB**) trong `user_data`.
ZIP công khai gọn nhẹ không phân phối lại wheel, DLL hoặc mô hình NVIDIA.
Sau khi tải xuống một lần, thư mục có thể được di chuyển đến một vị trí hoặc ổ đĩa khác mà
không cần cài đặt phần mềm toàn hệ thống.

Tất cả các tệp có thể thay đổi sẽ nằm dưới:

```text
models/       verified model files
user_data/    outputs, caches, logs, temporary files, and Gradio uploads
python/       private Python and CUDA runtime
ffmpeg/       private FFmpeg and ffprobe
```

### Lời nhắc cập nhật bản portable

Trong lịch sử, RC.12 là gói đầu tiên hỗ trợ trình cập nhật, vì vậy RC.11 và các bản cũ hơn
không thể tự phát hiện nó. Lần chuyển đổi đó cần cài RC.12 thủ công. Đây là bối cảnh lịch sử,
không phải hướng dẫn cài đặt hiện tại. Lời nhắc cập nhật mặc định là **Không**: không tải ZIP
cập nhật và không thay đổi tệp ứng dụng được quản lý nào nếu người dùng chưa đồng ý rõ ràng.

v0.1.1 là ranh giới hiện tại cho một lần cài mới thủ công.
Trình kiểm tra cập nhật của RC.12/RC.13 không phân tích đúng phản hồi GitHub có nhiều
bản phát hành, và các gói đó yêu cầu thư mục gốc mang số phiên bản trong mỗi ZIP
cập nhật.
Hãy cài mới v0.1.1 thủ công tại `C:\FM`; v0.1.1 giữ bộ phân tích bản phát hành đã sửa và
lược đồ cập nhật 2 và dùng thư mục gốc cố định, ngắn gọn cho các bản cập nhật tự động về sau.
Không giải nén đè lên cài đặt đang chạy. Giữ thư mục cũ cho đến khi cài đặt mới khởi động thành
công.
Chỉ sao chép những đầu ra đã hoàn tất hoặc cài đặt do người dùng sở hữu mà bạn thực sự
cần; hãy để FrameMend xác thực lại hoặc cài lại các gói mô hình.
Không hợp nhất `python`, `ffmpeg`, các giao dịch cập nhật, tệp tạm thời / cache, hoặc trạng
thái phục hồi đang chờ từ cài đặt cũ.

Trạng thái ngoại tuyến, hết thời gian chờ, giới hạn API GitHub, phản hồi sai định dạng,
bản phát hành có thể thay đổi hoặc lỗi xác minh không bao giờ chặn khởi động bình thường;
FrameMend ghi chẩn đoán cục bộ có giới hạn và mở phiên bản đã cài.
CLI bình thường không bao giờ yêu cầu hoặc cài đặt cập nhật ngầm.

Việc tự động áp dụng cập nhật chỉ được phép cho một bản phát hành GitHub chính xác,
bất biến từ
`CodaLilitari/framemend-portable`.
Bản tóm lược ZIP đã chọn phải khớp metadata tài sản bất biến của GitHub;
`UPDATE_MANIFEST.json` của nó phải tương ứng với mọi tệp ứng dụng được quản lý, và
`launcher.dat` phải liên kết với đúng manifest đó.
FrameMend chuẩn bị và xác minh ứng dụng trước khi thay tệp được quản lý, giữ bản sao
để hoàn tác và cài `launcher.dat` sau cùng làm dấu xác nhận trước khi mở lại ứng dụng.

Máy cập nhật không bao giờ sở hữu hoặc xóa `user_data/`, `models/`, `python/`, hoặc
`ffmpeg/`.
Đầu ra, cache, nhật ký, manifest phục hồi, dấu điều khoản đã chấp nhận,
gói mô hình được tải xuống, các thành phần NVIDIA tùy chọn và thời gian chạy riêng vẫn tồn
tại.
Nếu một bản phát hành không thể được chứng minh là không thay đổi và phù hợp nội bộ,
FrameMend có thể báo cáo nó nhưng sẽ không tự động áp dụng nó.

Sau khi bản cập nhật được chấp nhận mở lại FrameMend, một kiểm tra hợp đồng chỉ dùng
PowerShell sẽ chạy trước Python, PyTorch hoặc CUDA riêng.
Kiểm tra này so sánh schema runtime và mã băm chính xác của tệp yêu cầu trong bản phát
hành, cùng danh tính Python, pip, PyTorch, TorchVision, FFmpeg và runtime cục bộ của ứng dụng.
Runtime khớp hoàn toàn sẽ được dùng lại.
Runtime cũ sẽ được dựng lại trước từ các phụ thuộc được khóa bằng hash của bản
phát hành mới, còn thư mục `python/` hợp lệ cuối cùng được chuyển vào thư mục hoàn tác cố
định `.fmold`.
FrameMend chỉ giữ một thế hệ runtime liền trước; tên thư mục cố định sáu ký tự giữ cho
ngân sách độ dài đường dẫn Windows đã xác minh luôn xác định.
Nếu cài đặt gián đoạn sau khi chuyển runtime nhưng trước khi ghi dấu runtime mới, lần
khởi động sau sẽ khôi phục thế hệ `.fmold` đã xác minh.
Cơ chế này cho phép bản phát hành sau nâng cấp PyTorch mà không nhúng hoặc ghi đè trực
tiếp runtime riêng nặng nhiều gigabyte trong ZIP cập nhật gọn nhẹ.
Các phiên bản phụ thuộc cố định trong bản portable là hợp đồng có thẩm quyền. Muốn
dùng phiên bản tùy chỉnh, hãy cài từ mã nguồn trong môi trường do bạn quản lý thay vì sửa
runtime riêng của bản portable.

### Chẩn đoán sự cố

Sau khi bootstrap và kiểm tra trước khi khởi chạy hoàn tất, mỗi lần máy chủ ứng dụng khởi
động sẽ tạo một thư mục chạy cục bộ tại `user_data/logs/runs/<run-id>/`.
Thư mục chứa `console.log` (bản sao đầu ra console), `gpu.csv` (dữ liệu GPU theo chu kỳ),
`faults.log` (chẩn đoán lỗi Python) và `activity.json` (dấu mốc giai đoạn lô, mô hình và
video).
`status.running.json` tồn tại trong khi phiên đang hoạt động và thường được thay bằng
`status.completed.json` hoặc `status.failed.json` khi phiên kết thúc.

Các tệp này chỉ ở trên máy và không được tải lên. Thư mục chạy được giữ cho đến khi bạn
tự xóa, vì vậy hãy định kỳ dọn những thư mục không còn cần.
Nhật ký có thể chứa tên video và đường dẫn tệp đầy đủ; hãy xem lại trước khi chia sẻ.
Khởi động lại cưỡng bức, reset driver hoặc sự cố hệ thống có thể để lại
`status.running.json`. Điều đó chỉ có nghĩa là ứng dụng không ghi nhận được kết thúc bình
thường, không chứng minh ứng dụng gây ra sự cố.

### Dựng trình khởi chạy công khai hoặc kho FullOffline cục bộ cho nhà phát triển

Theo mặc định, trình dựng dành cho người bảo trì tạo gói khởi động gọn nhẹ:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1
```

Chỉ dành cho phát triển cục bộ, chế độ FullOffline có thể chuẩn bị sẵn runtime cốt lõi,
FFmpeg và ba tệp mô hình cốt lõi:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass `
  -File .\scripts\portable\build_windows_portable.ps1 `
  -FullOffline -RequireCuda
```

Trình dựng tạo kho ZIP64, tổng kiểm tra `.sha256`, `PORTABLE_BUILD.json` lược đồ 6,
danh mục chính xác các tệp được quản lý `UPDATE_MANIFEST.json` và dấu commit
`launcher.dat` liên kết với manifest trong `dist/`.
Nó sao chép một danh sách cho phép ứng dụng rõ ràng thay vì đóng gói môi trường hiện có của
người bảo trì.
`-AllowDirty` chỉ tạo thư mục staging `-DEVELOPMENT-LOCAL-ONLY` chưa đóng gói; chế độ này cố
ý không tạo ZIP, tệp tổng kiểm tra, manifest cập nhật hoặc `launcher.dat`, và không được
phát hành.

**FullOffline chỉ là công cụ cục bộ dành cho nhà phát triển.** CI và script phát hành
không được tải nó lên.
Ranh giới phát hành công khai dự kiến của v0.1.1 chỉ là ZIP khởi động gọn nhẹ cùng tệp
SHA-256, cho đến khi các vấn đề về mã nguồn tương ứng của FFmpeg, SBOM runtime, quyền
phân phối lại DLL Microsoft và tất cả giấy phép mô hình được giải quyết.

## Chế độ làm sạch

### LaMa — nhanh

LaMa xử lý theo lô các vùng cắt có hình mờ đã phát hiện. Trên RTX 5070 Ti, cấu hình tự
động mặc định dùng lô dò YOLO FP16 kích thước 16 và lô LaMa FP32 an toàn kích thước 8.
LaMa có thể chạy trên CPU, nhưng xử lý video sẽ chậm hơn đáng kể.

### E2FGVI-HQ — chất lượng theo thời gian

E2FGVI-HQ xử lý các khung hình theo đúng thứ tự trong những đoạn chồng lấp để tận dụng ngữ cảnh
theo thời gian và giảm nhấp nháy giữa các khung. Cấu hình RTX 5070 Ti mặc định:

- Đoạn 24 khung hình, chồng lấp 6 khung
- Bán kính lân cận 5 khung và tối đa 3 khung tham chiếu
- Lề vùng cắt ổn định 128 pixel
- Đệm mặt nạ backend 4 pixel cộng với cấu hình phạm vi đã chọn
- Giới hạn vùng cắt đã đệm là 1,25 triệu pixel
- Suy luận BF16 với một phần tích chập biến dạng nhỏ dùng FP32

Dự án E2FGVI-HQ thượng nguồn và checkpoint của dự án được xử lý theo **CC BY-NC 4.0**,
chỉ dùng phi thương mại nếu không có giấy phép riêng. Bản thích nghi FrameMend đang dùng
cũng chứa mã nguồn dẫn xuất từ FuseFormer, trong khi bản sửa đổi được đối chiếu không công bố
giấy phép. Vì vậy, thành phần E2FGVI-HQ kết hợp mang trạng thái `unverified` và yêu cầu
cả xác nhận cảnh báo giấy phép chưa giải quyết lẫn chấp nhận điều khoản phi thương mại;
việc xác nhận không phải là sự cho phép.

Mọi chế độ theo thời gian đều dừng cửa sổ tham chiếu tại các điểm cắt cảnh gắt đã phát hiện
và ranh giới quỹ đạo hình mờ. Điều này tránh đưa cảnh không liên quan hoặc một góc hình mờ khác
vào cùng cửa sổ suy luận theo thời gian, vốn là nguyên nhân thường gặp của hiện tượng rách hình
và bóng mờ trong vùng tái tạo.

### ProPainter — chất lượng cao tùy chọn

ProPainter dùng cơ chế lan truyền và inpainting video dựa trên Transformer cho các trường hợp chuyển
động hoặc kết cấu khó hơn. Gói tùy chọn theo nhu cầu đã xác minh có dung lượng khoảng
**0,19 GiB** và không nằm trong ZIP khởi động. Hãy xem và chấp nhận điều khoản phi thương
mại của S-Lab License 1.0 trước khi cài:

```powershell
.\python\python.exe -m framemend.model_packs install propainter --accept-noncommercial
```

### DiffuEraser — thử nghiệm

DiffuEraser bổ sung bước tinh chỉnh bằng khuếch tán trên kết quả sơ bộ của ProPainter. Gói đã
xác minh của riêng nó thêm khoảng **8,86 GiB**; tính cả phụ thuộc ProPainter, lượng tải tùy
chọn tổng cộng khoảng **9,05 GiB**. Bản thích nghi portable dùng PyTorch SDPA gốc, vùng cắt
cùng độ phân giải có giới hạn và block-level CPU offload để tạo đường chạy khả thi trên GPU 16 GB,
nhưng offload khiến quá trình này cực kỳ chậm.

```powershell
.\python\python.exe -m framemend.model_packs install diffueraser --accept-noncommercial
```

**Trạng thái xác minh:** manifest mô hình, tải xuống có thể tiếp tục, cách ly phụ thuộc,
nhập adapter, ranh giới đoạn và cơ chế CPU/offload đều có kiểm thử tự động. Với Diffusers
0.40.0, một phép suy luận CUDA tổng hợp có giới hạn đã đạt trên RTX 5070 Ti ở kích thước vùng
cắt tối thiểu mà backend hỗ trợ trên 256 pixel: 22 khung hình, 264×264, PCM hai bước. Tải mô hình
mất 24,643 giây và suy luận mất 19,186 giây. Các pixel ngoài mặt nạ khớp hoàn toàn; mức phân
bổ/dự trữ PyTorch cao nhất là **5,716,349,440/5,989,466,112 byte**, và cả hai bộ đếm trở về
33,554,432 byte sau khi giải phóng. Tổng mức sử dụng do driver báo cáo là 5.093 MiB trước và
4.969 MiB sau phép thử. Đây là phép thử tổng hợp chỉ đáp ứng mức tối thiểu, không phải
xác minh đại diện cho chất lượng hình ảnh, thời lượng hay độ ổn định của video thực.
DiffuEraser vẫn là tính năng thử nghiệm và cực kỳ chậm; hãy dùng E2FGVI-HQ hoặc ProPainter
cho quy trình đáng tin cậy.

### Unblend — khôi phục chính xác bên dưới hình mờ của chính bạn

Unblend không vẽ đè lên vùng có hình mờ. Công cụ này trừ đi hình mờ bán trong suốt, sửa
những gì bộ mã hóa video đã thay đổi ở mép hình mờ và không bao giờ thay đổi điểm ảnh
bên ngoài. Unblend chỉ dùng được cho hình mờ của một tài khoản và cần hồ sơ riêng tư đã
đo của hình mờ đó trong `models/unblend`; FrameMend không kèm theo và không tải hồ sơ
nào. Nếu không có hồ sơ, giao diện web không hiển thị công cụ này.

Trước tiên, Unblend đọc tên tài khoản trong hình mờ. Video mang hình mờ của tài khoản
khác bị từ chối và giữ nguyên, còn video không có hình mờ được chuyển qua mà không mã
hóa lại. Unblend nhận tệp gốc 1280×704 và 704×1280 ở 30 fps, dài tối đa khoảng 15 giây.
Vì không tải bộ dò hay gói mô hình, công cụ không cần xác nhận giấy phép; mức phủ mặt nạ
không ảnh hưởng đến Unblend.

Trong một phép đo có sẵn hình ảnh thật (1.184 khung hình), độ chính xác trên các điểm
ảnh của hình mờ là 44,1 dB PSNR, so với 24,8 dB của ProPainter và 24,2 dB của
DiffuEraser. Đây là kết quả cho hình mờ của một tài khoản, không phải benchmark chung.

## Phạm vi mặt nạ và ổn định theo thời gian

Giao diện Web cung cấp một lựa chọn **Phạm vi mặt nạ** cho mọi công cụ làm sạch:

- **Bảo thủ:** ổn định các kết quả dò đã xác minh mà không thêm đệm từ cấu hình sẵn. Chế
  độ này giữ lại nhiều hình ảnh nguồn nhất nhưng có thể còn viền hình mờ nhạt.
- **Tiêu chuẩn:** mặc định và được khuyến nghị. Chế độ này làm mượt hộp giới hạn theo từng
  cảnh một cách bền vững, chỉ phục hồi những khoảng trống dò ngắn có bằng chứng và thêm lề
  vừa phải theo độ phân giải.
- **Rộng hơn:** dùng cửa sổ theo thời gian dài hơn, nối những khoảng trống có bằng chứng dài hơn
  một chút và mở rộng mặt nạ thêm cho tên người dùng khó xử lý hoặc viền bán trong suốt. Đổi
  lại, công cụ phải tái tạo nhiều vùng hình ảnh thật hơn.

Mọi cấu hình sẵn đều ngăn một kết quả dò đơn lẻ lan thành quỹ đạo cho cả cảnh, dừng tại các
điểm cắt cảnh gắt và bước nhảy vị trí hình mờ, đồng thời từ chối lấp những khoảng trống dài không
có bằng chứng. **Rộng hơn** không cải thiện độ nhạy của YOLO; nó chỉ thay đổi cơ chế phục hồi
theo thời gian có giới hạn và mở rộng mặt nạ quanh những kết quả dò được giữ lại.

## Làm sạch và nâng độ phân giải NVIDIA tùy chọn (RC.9)

RC.9 tách NVIDIA Denoise, Deblur và nâng độ phân giải thành các điều khiển độc lập. Các
bước này chạy ngay trong ứng dụng portable PyTorch/Gradio; **không cần ComfyUI**. Mỗi giai đoạn
NVIDIA yêu cầu Windows 64 bit, runtime CPython 3.13.15 đi kèm, GPU NVIDIA GeForce RTX có CUDA hoạt
động và driver NVIDIA hiện hành tương thích. Cả driver Studio lẫn Game Ready đều có thể hoạt động;
Studio là lựa chọn thận trọng hơn cho khối lượng công việc sáng tạo kéo dài, nhưng chỉ nhánh
driver không thể bảo đảm ổn định.

- **Denoise:** mặc định tắt. Khi bật, có mức Thấp (mặc định), Trung bình, Cao hoặc Siêu cao
  độc lập.
- **Deblur:** mặc định tắt độc lập, cũng có mức Thấp (mặc định), Trung bình, Cao hoặc Siêu cao.
- Có thể bật cả hai hiệu ứng làm sạch. Khi đó giao diện hiển thị cảnh báo nâng cao về mất
  kết cấu, quầng sáng, rung viền và xử lý quá mức.
- **Nâng độ phân giải:** mặc định tắt.
- **Mục tiêu:** mặc định UHD, với các lựa chọn FHD, QHD, UHD và 1.5x/2x/3x/4x giữ đúng tỷ
  lệ. Nguồn không bao giờ bị kéo méo hoặc thu nhỏ để đáp ứng mục tiêu.
- **Mô hình nâng độ phân giải:** mặc định **Standard High**; cũng có Standard Ultra,
  Clean-source High và Clean-source Ultra. Chế độ Standard phù hợp video nén thông thường; chế độ
  clean-source dành cho nguồn sạch, bitrate cao.
- **Codec:** mặc định Tự động. Chế độ này chọn H.264 khi cả hai chiều đầu ra không quá 4096
  pixel, và HEVC khi một trong hai chiều vượt 4096. H.264 được chọn rõ ràng ngoài giới hạn này
  sẽ bị từ chối kèm hướng dẫn; mọi chiều vượt 8192 đều bị từ chối.

Phần chấp nhận điều khoản NVIDIA xuất hiện khi chọn làm sạch hoặc nâng độ phân giải.
Lần dùng đầu yêu cầu chấp nhận rõ ràng [NVIDIA Software License
Agreement](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-software-license-agreement/),
[AI Product Terms](https://www.nvidia.com/en-us/agreements/enterprise-software/product-specific-terms-for-ai-products/)
và [Open Model License](https://www.nvidia.com/en-us/agreements/enterprise-software/nvidia-open-model-license/).
Ứng dụng sau đó tải và xác minh wheel chính thức đã cố định [`nvidia-vfx`
0.1.0.1](https://pypi.org/project/nvidia-vfx/).
0.1.0.1](https://pypi.org/project/nvidia-vfx/). Bản tải khoảng 468 MiB được giải nén thành khoảng
793 MiB trong `user_data`; ZIP công khai gọn nhẹ không phân phối lại wheel, DLL hay mô hình NVIDIA.

Các lựa chọn xử lý và tên đầu ra là:

| Xử lý | Đầu ra |
| --- | --- |
| Chỉ xóa hình mờ | `*_clean` |
| Denoise trực tiếp / Deblur | `*_dn`/`*_db` |
| Denoise trực tiếp + Deblur | `*_dn_db` |
| Nâng độ phân giải trực tiếp | `*_up` |
| Làm sạch trực tiếp + nâng độ phân giải | `*_dn_up` / `*_db_up` |
| Denoise + Deblur trực tiếp + nâng độ phân giải | `*_dn_db_up` |
| Xóa hình mờ + làm sạch | `*_clean_dn` / `*_clean_db` |
| Xóa hình mờ + Denoise + Deblur | `*_clean_dn_db` |
| Xóa hình mờ + nâng độ phân giải | `*_clean_up` |
| Xóa hình mờ + một bước làm sạch + nâng độ phân giải | `*_clean_dn_up` / `*_clean_db_up` |
| Xóa hình mờ + cả hai bước làm sạch + nâng độ phân giải | `*_clean_dn_db_up` |

Hậu tố rút gọn là `_clean` (xóa hình mờ), `_dn` (Denoise), `_db` (Deblur) và `_up` (nâng độ
phân giải), luôn theo thứ tự xử lý. Manifest phục hồi hiện có tiếp tục dùng đúng tên tệp cũ đã
ghi lại.

Có thể tắt xóa hình mờ để chạy chỉ Denoise, chỉ Deblur, cả hai bước làm sạch, chỉ nâng độ
phân giải hoặc bất kỳ chuỗi làm sạch và nâng độ phân giải được hỗ trợ. Ứng dụng chỉ từ
chối lô khi xóa hình mờ, cả hai hiệu ứng làm sạch và nâng độ phân giải đều tắt. Tệp gốc
không bao giờ bị sửa.

Khi bật xóa hình mờ, tất cả video được làm sạch tuần tự. Theo mặc định, mỗi bản chính
`*_clean` gốc được công bố trước. Bỏ chọn **Giữ bản chính đã xóa hình mờ** để chỉ
lược bỏ tệp được tạo sau khi bản dẫn xuất NVIDIA được xác minh và một lần xác minh
mạnh mới xác nhận tệp `_clean` đó chưa thay đổi. FrameMend không xóa tệp mà người dùng đã thay
thế hoặc chỉnh sửa. Sau đó, bộ dò và công cụ làm sạch được giải phóng hoàn toàn trước khi
một worker NVIDIA cô lập khởi động. Với mỗi khung hình, worker tuân thủ nghiêm ngặt:

```text
decode → optional Denoise → optional Deblur → optional Upscale → one download/final encode
```

Denoise → Deblur → Upscale là suy luận kỹ thuật của FrameMend. NVIDIA mô tả Denoise và Deblur
là các thao tác giữ nguyên độ phân giải, đồng thời nêu Deblur có ích trước super resolution, nhưng không
quy định thứ tự giữa hai hiệu ứng làm sạch. Deblur trên nội dung nhiễu có thể khuếch đại artefact;
hãy kiểm tra cẩn thận kết quả dùng cả hai bước làm sạch.

Làm sạch diễn ra trước khi nâng độ phân giải, nhưng không lưu tệp trung gian chỉ làm sạch
bằng NVIDIA nếu sau đó còn nâng độ phân giải. Bản chính `*_clean` gốc được giữ theo mặc định.
Nếu bỏ chọn giữ lại, FrameMend chỉ xóa tệp đã tạo sau khi bản dẫn xuất NVIDIA được xác minh
và một lần xác minh mạnh mới khẳng định tệp sạch đó không thay đổi. Tệp sạch do người dùng thay
thế hoặc chỉnh sửa sẽ được giữ lại. Khi hủy hoặc NVIDIA gặp lỗi nghiêm trọng trong lúc thiết lập, giao
diện và manifest phục hồi sẽ hiển thị mọi bản dự phòng `*_clean` đã xác minh và còn được giữ,
đồng thời duy trì khả năng phục hồi. Tác vụ chỉ xóa hình mờ luôn giữ đầu ra. Khi tắt xóa hình
mờ, worker nhận trực tiếp nguồn chưa bị thay đổi.

Đầu ra H.264 dùng NVENC khi kiểm tra trước thành công; HEVC dùng bộ mã hóa HEVC NVENC tương ứng
và nhãn `hvc1` để tương thích MP4. Nếu kiểm tra NVENC thất bại, console và nhật ký sẽ báo rõ
phương án dự phòng x264 hoặc x265 bằng phần mềm. Bản dẫn xuất NVIDIA vẫn **có suy hao** ngay
cả khi container là MKV. Âm thanh, metadata, chương và luồng phụ trợ tương thích được giữ khi container
đầu ra cho phép.

Video Super Resolution có thể tái tạo chi tiết mịn hợp lý, nhưng không thể khôi phục thông tin chưa
từng có trong nguồn. API Python của NVIDIA được áp dụng theo từng khung, nên tích hợp này không
tuyên bố có nhận thức theo thời gian. Hãy giữ bản gốc và, khi bật xóa hình mờ, bản chính `*_clean`
gốc làm nguồn lưu trữ/chỉnh sửa. Kiểm tra bản dẫn xuất ở khuôn mặt, chữ, đường mảnh, chuyển
động nhanh, làm mịn quá mức và rung viền. Nâng độ phân giải cải thiện khả năng trình bày,
không cải thiện độ chính xác khi xóa hình mờ.

Đường xử lý NVIDIA ban đầu hỗ trợ đầu vào SDR 8 bit, tốc độ khung hình cố định, không xoay
và pixel vuông. Nguồn HDR/10 bit, tốc độ khung hình biến đổi, có xoay hoặc anamorphic sẽ bị bỏ qua
thay vì âm thầm chuyển đổi hay kéo méo. Với đầu vào được chấp nhận, đường ống RGB dùng phạm
vi màu và ma trận chuyển đổi được chỉ định rõ theo nguồn thay vì mặc định ngầm của FFmpeg. Xem
[API Python của NVIDIA](https://docs.nvidia.com/maxine/vfx-python/latest/api.html) và
[tài liệu Video Super Resolution](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
để biết API cơ sở và giới hạn bộ lọc.

Phương án hai hiệu ứng làm sạch và nâng độ phân giải trước đó đã vượt qua cổng xác minh có
giới hạn của rc.8 ngày 2026-08-03 trên RTX 5070 Ti. Chuỗi ba hiệu ứng Denoise → Deblur → Upscale
của RC.9 đã vượt qua riêng
[ma trận RTX 5070 Ti có giới hạn](docs/validation/rc9-rtx-5070-ti.md) trong cùng ngày: ba lần
chạy liên tiếp toàn chuỗi, các chế độ chỉ làm sạch, HEVC trên 4096, hủy và phục hồi, kiểm tra âm
thanh/nhịp khung, worker thoát và VRAM được hoàn trả đều hoàn tất mà không OOM hay reset driver.
Kiểm tra trực quan trên nội dung tổng hợp cho thấy cạnh bị làm mịn nhìn thấy được và có quầng
sáng/rung viền nhẹ sau toàn chuỗi. Vì vậy, đường kết hợp vẫn là lựa chọn nâng cao phụ thuộc
nguồn, không phải khuyến nghị chất lượng chung.

## Chất lượng đầu ra và bảo toàn nguồn

Giao diện Web mặc định dùng **Chất lượng cao — khuyến nghị**. Trên hệ thống CUDA, chế độ
này dùng NVENC P7, CQ16, phân tích multipass ở độ phân giải đầy đủ và không đặt trần theo bitrate
nguồn. Đây vẫn là H.264 có suy hao, nhưng bước mã hóa xóa hình mờ không thay đổi kích thước
hay nâng độ phân giải. Làm sạch/nâng độ phân giải NVIDIA tùy chọn dùng một lần mã hóa cuối
riêng. Hồ sơ xóa hình mờ Cân bằng giữ cấu hình P6/CQ18 nhỏ và nhanh hơn.

**Bản chính không mất dữ liệu** lưu các khung BGR đã làm sạch bằng FFV1 level 3 trong MKV.
Chế độ này không tạo thêm một thế hệ video có suy hao, nhưng tệp rất lớn và khả năng phát gốc trên
Windows/trình duyệt còn hạn chế; nên dùng VLC, mpv, FFmpeg hoặc trình biên tập hỗ trợ FFV1.

Khi bộ dò không tìm thấy hình mờ trong bất kỳ khung đã giải mã nào, đầu ra thông thường được
sao chép từng byte sang tên `_clean` cùng loại container thay vì giải mã và mã hóa lại. Nếu đã chọn
MKV không mất dữ liệu, các luồng gốc được remux không mất dữ liệu sang MKV, không mã hóa lại.
Với video đã chỉnh sửa, âm thanh nguồn tương thích được sao chép luồng không mã hóa lại; chỉ
chuyển sang AAC khi container đầu ra không chấp nhận codec âm thanh gốc.

## Xử lý video theo lô

Dùng **Duyệt và thêm video** để mở bộ chọn nhiều tệp của Windows. Giữ Ctrl hoặc Shift để
chọn nhiều tệp, bấm lại nút để thêm lựa chọn khác, hoặc kéo nhiều tệp MP4, MOV, AVI hay MKV
vào danh sách. Giữ **Xóa hình mờ** bật để làm sạch lô, hoặc tắt để làm sạch NVIDIA trực
tiếp, nâng độ phân giải hoặc cả hai. Sau đó chỉ bấm **Xử lý video đã chọn** một lần.

Thư mục cố định được hiển thị trong giao diện Web. Các lô portable được lưu tại:

```text
<portable-folder>\user_data\gradio_outputs\
b_YYYYMMDD_HHMMSS_xxxxxx\
```

Giao diện Web chạy từ mã nguồn mặc định dùng
`<repository>\gradio_outputs\b_YYYYMMDD_HHMMSS_xxxxxx\`, hoặc cùng đường dẫn bên dưới
`FRAMEMEND_DATA_DIR` khi biến này được đặt. CLI được hỗ trợ mặc định dùng
`user_data\cli_outputs\b_<timestamp>_<id>\`; `--output-dir` chọn thư mục lô, còn `--output` yêu cầu
chính xác một đầu vào đã phân giải.

Khi bật xóa hình mờ, video chạy tuần tự để giữ bộ nhớ GPU ổn định trong khi bộ dò và công cụ
làm sạch đã chọn vẫn được nạp cho giai đoạn làm sạch. Ở chế độ NVIDIA trực tiếp, cả hai đều
không được nạp: đầu vào gốc được giao cho worker NVIDIA cô lập; worker này nạp hiệu ứng đã
chọn một lần cho cả hàng đợi rồi thoát sau đó.
Ngay khi một video kết thúc, nó xuất hiện trong danh sách các tệp đã hoàn thành và vẫn còn
trong thư mục đầu ra được hiển thị.
Đầu ra sạch thông thường giữ phần mở rộng container của nguồn, chẳng hạn `name_clean.mp4` hoặc
`name_clean.mov`; bản chính không mất dữ liệu dùng `name_clean.mkv`. Chỉ thêm hậu tố số khi trùng tên.
Giao diện Web không còn chờ hoặc tạo một ZIP kết quả gộp.

Khi bật xóa hình mờ và bất kỳ giai đoạn NVIDIA nào, ứng dụng tạo các đầu ra sạch gốc,
giải phóng công cụ xóa, rồi xử lý mọi mục thành công trong một giai đoạn NVIDIA. Các bản chính
này được giữ theo mặc định; bỏ chọn giữ lại để chỉ giữ bản dẫn xuất NVIDIA đã xác minh sau
khi một lần xác minh mạnh mới cũng xác nhận tệp `_clean` đã tạo không thay đổi. Tệp do người
dùng thay thế hoặc chỉnh sửa sẽ được giữ. Không lưu tệp trung gian chỉ làm sạch bằng NVIDIA.

Khi tắt xóa hình mờ, đầu vào gốc đi thẳng vào các giai đoạn NVIDIA đã chọn. Không có tệp
trung gian `name_clean.*`, và mọi bản gốc vẫn nguyên vẹn.

Dùng **Dừng lô hiện tại** để yêu cầu hủy mà không phải xếp sau hàng đợi GPU. Trong khi
NVIDIA đang xử lý, trình giám sát kiểm tra tín hiệu này và kết thúc an toàn cây tiến trình worker; mọi
đầu ra đã hoàn tất, bản chính sạch gốc và đầu vào gốc vẫn sẵn có. Nếu công cụ làm sạch hoặc
bản tải đã xác minh đang hoạt động, nó sẽ dừng hợp tác tại điểm an toàn kế tiếp.

### Khôi phục các lô bị gián đoạn

Pipeline chung của giao diện Web và CLI ghi nguyên tử `batch_state.json` schema 3 sau khi thiết lập
và sau mỗi mục hoặc giai đoạn đã xác minh. Manifest ghi lại chính xác cài đặt, dấu vân tay
nguồn, đầu ra dự kiến, phần đã xác minh hoàn tất, lỗi, hủy và công việc đang chờ. Ở lần khởi
động sau, bảng **Phục hồi lô bị gián đoạn** chỉ xuất hiện khi có manifest có thể phục hồi.

Phục hồi luôn cần thao tác thủ công. **Tiếp tục** khôi phục đúng cài đặt đã lưu, xác minh lại
đầu ra hiện có, giữ các tệp hoàn tất hợp lệ và chỉ thử lại phần đang chờ hoặc bị gián đoạn.
**Bỏ qua** đánh dấu lô là đã từ bỏ mà không xóa nguồn, đầu ra, nhật ký hay manifest. Manifest
mới duy trì danh tính SHA-256 mạnh cho từng nguồn. Bản ghi lại chỉ thay timestamp chỉ được chấp nhận
khi các byte vẫn khớp danh tính này. Khả năng tương thích Web RC.11 cũ được giới hạn trong cache
tải lên Gradio đã cấu hình và mã băm seed đã xác minh; đường dẫn tùy ý cũng như thay đổi đường
dẫn, kích thước hay nội dung vẫn bị từ chối. Manifest schema 1 và schema 2 còn khả năng phục
hồi vẫn được nạp và nâng cấp nguyên tử lên schema 3 ở lần ghi sau. Người dùng CLI chạy
`framemend recover`.

Trong khi phục hồi đang chạy, các nút Đặt lại, Bỏ qua và bộ chọn bị vô hiệu hóa; khóa
một-lần-chạy phía máy chủ từ chối yêu cầu trùng lặp. Chi tiết xác minh và lỗi có giới hạn được hiển
thị trong vùng trạng thái. Chỉ những tệp mới hoàn tất trong lần thử hiện tại mới được công bố lên
giao diện Web; đầu ra cũ đã xác minh vẫn nằm trong thư mục được hiển thị mà không bị băm lại.

Các thư mục lô mặc định/Web giữ `batch_state.json` bên cạnh tệp video. Đích CLI `--output-dir`
hoặc `--output` được dùng lại sẽ lưu bản ghi phục hồi an toàn khi trùng tên tại
`.fm-b\<batch-id>.json`; dùng
`framemend recover --root <output-folder>` để liệt kê.
Bản ghi cũ `processed_*\batch_state.json` và
`.framemend-batches\<batch-id>\batch_state.json` vẫn có thể đọc tại chỗ; phục hồi không bao giờ đổi tên
đầu ra đã xác minh.

## Dòng lệnh được hỗ trợ và pipeline Python

Người dùng bản portable chạy **`framemend-cli.bat`**. Người dùng mã nguồn hoặc gói đã cài chạy
`framemend` hoặc `python -m framemend`. Các lệnh được hỗ trợ là:

- `framemend process`
- `framemend recover`
- `framemend doctor`
- `framemend models status|install`
- `framemend licenses [--json]`
- `framemend web [--open-browser]`

`process` chấp nhận nhiều tệp hoặc thư mục, không duyệt thư mục con trừ khi có `--recursive`,
và hỗ trợ xóa hình mờ, một hoặc cả hai hiệu ứng làm sạch, nâng độ phân giải và mọi chuỗi được
hỗ trợ. CLI không bao giờ ngầm chấp nhận điều khoản của thành phần. Xem
[tham chiếu CLI đầy đủ](docs/cli-reference.md) để biết cờ, quy tắc đầu ra, ví dụ, phục hồi và mã thoát.

Giao diện Web, CLI và API lô Python được hỗ trợ đều là adapter trên `framemend.pipeline`.
RC.9 là bước ngắt namespace hoàn toàn: không có shim nhập `sorawm`, alias `SoraWM` hay fallback biến môi
trường `SORAWM_*`. Dữ liệu phục hồi lô hiện có được di chuyển để bảo toàn dữ liệu, không phải
để duy trì tương thích API. Xem [hướng dẫn dành cho nhà phát triển](docs/developer-guide.md).

## Ngôn ngữ giao diện Web

Bộ chọn ở đầu trang cục bộ cung cấp:

- English (`en`, default)
- Russian / Русский (`ru`)
- Ukrainian / Українська (`uk`)
- German / Deutsch (`de`)
- Modern Choctaw / Chahta Anumpa (`cho`)
- Simplified Chinese / 简体中文 (`zh-Hans`)
- Traditional Chinese / 繁體中文 (`zh-Hant`)
- Japanese / 日本語 (`ja-JP`)
- Korean / 한국어 (`ko-KR`)
- Latin American Spanish / Español — Latinoamérica (`es-419`)
- Brazilian Portuguese / Português — Brasil (`pt-BR`)
- French / Français (`fr-FR`)
- Thai / ไทย (`th-TH`)
- Vietnamese / Tiếng Việt (`vi-VN`)

Đây là mười bốn ngôn ngữ có thể chọn trong ứng dụng.
Tiếng Anh vẫn là mặc định; tiếng Trung giản thể và phồn thể được chọn độc lập thay vì suy
đoán từ ngôn ngữ của trình duyệt hoặc hệ điều hành.

OpenAI [trang ra mắt Sora 2](https://openai.com/index/sora-2/) ghi lại đợt triển khai ban đầu tại Hoa Kỳ
và Canada nhưng không công bố số liệu phổ biến theo từng quốc gia. Một
[bài báo TechCrunch đương thời](https://techcrunch.com/2025/11/06/sora-for-android-saw-nearly-half-a-million-installs-on-its-first-day/)
ghi nhận đợt ra mắt Android trong lịch sử bao phủ Hoa Kỳ, Canada, Nhật Bản, Hàn Quốc, Đài Loan, Thái Lan
và Việt Nam. OpenAI cũng từng đăng thông tin Sora 2 bằng
[tiếng Nhật](https://openai.com/ja-JP/index/sora-2/),
[tiếng Hàn](https://openai.com/ko-KR/index/sora-2/),
[tiếng Tây Ban Nha Mỹ Latinh](https://openai.com/es-419/index/sora-2/),
[tiếng Bồ Đào Nha Brazil](https://openai.com/pt-BR/index/sora-2/),
[tiếng Pháp](https://openai.com/fr-FR/index/sora-2/),
[tiếng Thái](https://openai.com/th-TH/index/sora-2/) và
[tiếng Việt](https://openai.com/vi-VN/index/sora-2/). Nhóm ngôn ngữ này nhằm bao phủ các thị trường
ra mắt và đối tượng rộng hơn, không phải xếp hạng độ phổ biến đã được xác minh; nó cũng không
chứng minh khả năng sẵn có, sự chứng thực hay một đợt triển khai hiện tại ở quốc gia cụ thể. Các
trang OpenAI đã bản địa hóa hiện ghi rằng trải nghiệm Sora gốc đã ngừng hoạt động vào ngày 26
tháng 4 năm 2026, vì vậy không thể dùng chúng để chứng minh sản phẩm hiện còn khả dụng.

Bản địa hóa tiếng Choctaw dùng chính tả quốc gia Choctaw đương đại khi có bằng chứng, và giữ lại
thuật ngữ kỹ thuật tiếng Anh rõ ràng khi không thể xác minh thuật ngữ phần mềm chuẩn. Chúng tôi hoan
nghênh cộng đồng xem xét.

## Cài đặt từ mã nguồn

Bộ khởi động portable ở trên được khuyến nghị cho người dùng Windows. Nhà phát triển có
thể cài đặt từ nguồn với [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

Nền tảng mã nguồn có thể tái lập là CPython 3.13.15. Trên các hệ thống Windows/Linux x86-64
được hỗ trợ, dự án chọn PyTorch 2.13.0 với CUDA 13.0.
FFmpeg phải được cài đặt hoặc đặt trong `ffmpeg/` cho môi trường nguồn thủ công.

Chạy lệnh Web được hỗ trợ mà không tự mở trình duyệt:

```bash
python -m framemend web
```

Chỉ thêm `--open-browser` khi muốn tự mở. `run.bat` của bản portable vẫn là trình khởi động
hướng đến trình duyệt.

Sử dụng lô Python được hỗ trợ:

```python
from pathlib import Path

from framemend import BatchRequest, BatchSettings, process_batch

result = process_batch(
    BatchRequest(
        inputs=(Path("input.mp4"),),
        output_dir=Path("outputs"),
        settings=BatchSettings(
            watermark=True,
            cleaner="lama",
            preserve_clean_master=True,
            accept_unresolved_licenses=True,
        ),
    )
)

for output in result.outputs:
    print(output)
```

## Tùy chọn nâng cao

Các giá trị mặc định portable phù hợp với RTX 5070 Ti. Các biến môi trường tùy chọn gồm:

- `FRAMEMEND_DETECTION_BATCH_SIZE`
- `FRAMEMEND_INPAINT_BATCH_SIZE`
- `FRAMEMEND_UNBLEND_BATCH_SIZE`
- `FRAMEMEND_USE_NVENC=0` để buộc phần mềm x264
- `FRAMEMEND_OUTPUT_QUALITY=balanced|source_faithful|lossless_master`
- `FRAMEMEND_MASK_COVERAGE=conservative|standard|wider`
- `FRAMEMEND_NVENC_PRESET`, `FRAMEMEND_NVENC_CQ` và `FRAMEMEND_NVENC_MULTIPASS`
- `FRAMEMEND_GRADIO_PORT` để yêu cầu cổng cục bộ cố định
- `FRAMEMEND_E2FGVI_CLIP_LENGTH`
- `FRAMEMEND_E2FGVI_OVERLAP`
- `FRAMEMEND_E2FGVI_NEIGHBOR_STRIDE`
- `FRAMEMEND_E2FGVI_MAX_REFS`
- `FRAMEMEND_E2FGVI_ROI_MARGIN`
- `FRAMEMEND_E2FGVI_MASK_PADDING`
- `FRAMEMEND_E2FGVI_MAX_ROI_PIXELS`
- `FRAMEMEND_E2FGVI_BF16`
- `FRAMEMEND_E2FGVI_COMPILE`

## Bộ dữ liệu

Tác giả ban đầu đã công bố bộ dữ liệu máy dò có nhãn trên [Hugging
Face](https://huggingface.co/datasets/LLinked/sora-watermark-dataset).

## Giấy phép và thông báo

> **Đây là kiểm tra tuân thủ kỹ thuật, không phải tư vấn pháp lý.** Các mục chưa giải quyết vẫn
> là chưa giải quyết; không được trình bày FrameMend Portable v0.1.1 là đã hoàn tất mọi vấn đề giấy
> phép. Chấp nhận điều khoản hoặc xác nhận cảnh báo không trao quyền và không thay thế việc đánh
> giá quyền cho mục đích sử dụng và phân phối lại dự kiến.

FrameMend Portable vẫn là fork Apache-2.0 của SoraWatermarkCleaner do linkedlist771 tạo ra.
Tệp [LICENSE](LICENSE) ở thư mục gốc được giữ nguyên.
FrameMend Portable hoạt động độc lập, không liên kết và không được linkedlist771, OpenAI
hoặc NVIDIA.
Các thành phần tùy chọn / thời gian chạy giữ lại giấy phép riêng và tình trạng chưa được
giải quyết:

- Ultralytics vẫn được phân phối tạm thời theo AGPL-3.0, bao gồm toàn bộ văn bản AGPL và vị
  trí nguồn.
- Dự án/checkpoint E2FGVI-HQ thượng nguồn và ProPainter có điều khoản phi thương mại. Bản
  thích nghi E2FGVI của FrameMend chứa mã nguồn dẫn xuất từ FuseFormer mà bản sửa đổi được đối
  chiếu không công bố giấy phép; ánh xạ mã nguồn ProPainter/RAFT và DiffuEraser đã sửa đổi cũng
  chưa được ghim đầy đủ. Các thành phần này vẫn mang trạng thái `unverified`. Các thành phần
  Stable Diffusion có điều khoản OpenRAIL riêng, và NVIDIA VFX yêu cầu điều khoản NVIDIA riêng.
- Nguồn gốc mã và trọng số của LaMa/Big-LaMa cùng SpyNet/OpenMMLab được ghi riêng. Giấy phép
  mã không tự động là giấy phép cho trọng số mô hình; các mục vẫn là `unverified` khi quyền
  đối với trọng số chưa được xác lập độc lập.
- Kho lưu trữ trọng số PCM không công bố giấy phép. Trạng thái của nó chưa được
  giải quyết, không phải Apache-2.0.
- Phiên bản FFmpeg di động là GPL. FullOffline vẫn là công cụ của nhà phát triển địa phương
  và không phải là một tài sản phát hành công khai.

Hãy xem ranh giới giấy phép mã nguồn trong [LICENSE_SCOPE.md](LICENSE_SCOPE.md), toàn bộ
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md), manifest máy có thể đọc
[THIRD_PARTY_COMPONENTS.json](THIRD_PARTY_COMPONENTS.json) và
[kiểm tra giấy phép kỹ thuật v0.1.0](docs/license-audit/windows-cuda-v0.1.0.md) trước khi sử dụng,
phân phối lại hoặc triển khai thương mại.

## Trích dẫn

Vui lòng giữ lại trích dẫn của dự án ban đầu:

```bibtex
@misc{sorawatermarkcleaner2025,
  author = {linkedlist771},
  title = {SoraWatermarkCleaner},
  year = {2025},
  url = {https://github.com/linkedlist771/SoraWatermarkCleaner}
}
```

## Những lời cảm ơn

- **linkedlist771** cho dự án và máy dò SoraWatermarkCleaner ban đầu
- **Andrei Pemberton** ([@andreipemberton](https://github.com/andreipemberton)) và
  **Coda Lilitari** (cộng tác viên lập trình AI)
  cho runtime Windows portable của fork này, tối ưu CUDA/dòng RTX 50, hàng đợi lô dạng luồng,
  mười bốn ngôn ngữ giao diện Web có thể chọn, tích hợp bốn công cụ, an toàn theo cảnh/quỹ đạo,
  gói mô hình tùy chọn đã xác minh, chuỗi làm sạch/nâng độ phân giải NVIDIA VFX, phục hồi lô
  bị gián đoạn, hồ sơ đầu ra bảo toàn nguồn, NVENC và cải tiến độ tin cậy
- [IOPaint](https://github.com/Sanster/IOPaint) cho tích hợp LaMa mà đường chạy tập trung dựa trên
- [E2FGVI](https://github.com/MCG-NKU/E2FGVI) cho kiến trúc inpainting theo thời gian
- [ProPainter](https://github.com/sczhou/ProPainter) và
  [DiffuEraser](https://github.com/lixiaowen-xw/DiffuEraser) cho kiến trúc inpainting video tùy chọn
- [NVIDIA Video Effects](https://docs.nvidia.com/maxine/vfx/latest/Filters/VideoSuperResolution.html)
  cho runtime Video Super Resolution được cấp phép riêng
- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) cho khả năng phát hiện đối tượng
