# Bài tập lớn Pacman UET

Lục Văn Khoa · 23020748 · K68E-RE · 2026

Kho GitHub công khai: https://github.com/23020748-cmyk/pacman-ai-uet-23020748

Tải tệp `Pacman_UET_LucVanKhoa_23020748.zip` trong kho và giải nén để có đầy đủ cấu trúc mã nguồn, dữ liệu, trọng số và kết quả. Báo cáo Word được lưu riêng để dễ tải. Các lệnh bên dưới chạy trong thư mục vừa giải nén.

Triển khai Project 1, 2, 3 và 5 trên mã khung UC Berkeley CS188 Spring 2026. Mỗi dự án giữ một thư mục riêng để tránh xung đột các module cùng tên. Giữ nguyên thông tin bản quyền và ghi nhận tác giả trong mã gốc. Bộ bài được xây dựng với hỗ trợ Codex; phần khai báo công cụ AI của học phần cần phản ánh việc hỗ trợ này.

## Cài đặt

Đã chạy với Python 3.12.14 trên Windows, CPU. Project 1 đến 3 dùng thư viện chuẩn Python. Project 5 cần PyTorch, NumPy, Matplotlib. Khuyến nghị môi trường ảo riêng:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Nếu PowerShell không cho kích hoạt môi trường, dùng trực tiếp `.venv\Scripts\python.exe` thay cho `python`; không cần đổi chính sách hệ thống. Giao diện Pacman và Crawler cần Tkinter, thường có sẵn trong bản Python từ python.org. Các lệnh `--no-graphics` và thí nghiệm không cần mở cửa sổ đồ họa.

## Kiểm thử từng dự án

Chạy từ thư mục gốc bộ bài:

```powershell
python verify.py
python run_ml_tests.py --seed 188
```

`verify.py` chạy autograder gốc cho Project 1, 2, 3. `run_ml_tests.py` giữ seed Python, NumPy, PyTorch và chạy autograder gốc Project 5; đồng thời lưu trọng số, lịch sử học và các số đo trong `results/machinelearning/`. Muốn chỉ chạy một câu ML: `python run_ml_tests.py --seed 188 -q q4`.

Có thể kiểm thử trực tiếp trong từng thư mục:

```powershell
cd search
python autograder.py --no-graphics
cd ..\multiagent
python autograder.py --no-graphics
cd ..\reinforcement
python autograder.py --no-graphics
cd ..\machinelearning
python autograder.py --no-graphics
```

Điểm trong nhật ký là điểm kiểm thử cục bộ; bài phản ánh sử dụng AI/cộng tác viên trên website học phần không nằm trong autograder. Không có thao tác nộp bài nào được thực hiện.

## Demo

Mỗi lệnh sau chạy trong thư mục tương ứng:

```text
search:
python pacman.py -l mediumMaze -p SearchAgent -a fn=astar,heuristic=manhattanHeuristic
python pacman.py -l mediumCorners -p AStarCornersAgent
python pacman.py -l trickySearch -p AStarFoodSearchAgent
python pacman.py -l uetLargeMaze -p SearchAgent -a fn=astar,heuristic=manhattanHeuristic -z 0.4

multiagent:
python pacman.py -l smallClassic -p AlphaBetaAgent -a depth=2,evalFn=better -f
python pacman.py -l uetLargeClassic -p ExpectimaxAgent -a depth=2,evalFn=better -k 2 -f -z 0.6

reinforcement:
python gridworld.py -a value -i 100 -k 10
python pacman.py -p PacmanQAgent -x 2000 -n 2010 -l smallGrid -q
python pacman.py -p ApproximateQAgent -a extractor=SimpleExtractor -x 50 -n 60 -l mediumClassic -q
python crawler.py
```

## Chạy lại phần mở rộng

```powershell
python experiments.py search
python experiments.py multiagent
python experiments.py reinforcement
python crawler_extended.py
```

Các lệnh phải chạy trong các tiến trình riêng, như trên, vì các bộ mã khung có module trùng tên. `experiments.py` tạo bản đồ bằng seed 188 trước khi chạy. Dữ liệu xuất CSV trong `results/`:

- `search.csv`: 4 thuật toán × 4 bản đồ, lặp 5 lần, thời gian trung vị của phần lập kế hoạch.
- `corners.csv`: BFS và A* trên hai bản đồ góc.
- `multiagent.csv`: mỗi thuật toán dùng depth 2, hai ma ngẫu nhiên, 5 seed, tối đa 300 vòng Pacman; ghi điểm, thắng, số bước, cờ dừng giới hạn, số trạng thái kế tiếp tạo khi lập kế hoạch, tổng thời gian quyết định.
- `reinforcement.csv`: Q bảng và Q xấp xỉ, 3 seed; 2000 tập học và 100 tập thử trên smallGrid; 100 tập học và 30 tập thử trên uetLargeClassic; tối đa 400 vòng mỗi ván. Tham số PacmanQAgent: epsilon 0.05, alpha 0.2, gamma 0.8; epsilon và alpha tự về 0 khi hết tập học.
- `crawler.csv`: vật lý Crawler gốc với canvas rỗng, 10000 bước học và 1000 bước thử, 3 seed. Khoảng cách dùng đơn vị của mô phỏng.
- `crawler_extended.csv`: cấu hình bổ sung 100000 bước học với epsilon 0.2, alpha 0.2, gamma 0.9, 1000 bước thử, 3 seed. Thay đổi đồng thời ngân sách và tham số; không quy mức cải thiện cho riêng một yếu tố.

Thời gian phụ thuộc máy và tải hệ thống. Số seed còn nhỏ, không dùng chênh lệch vài ván để khẳng định một thuật toán luôn tốt hơn. Tỉ lệ thắng tính trên toàn bộ số ván thử, kể cả ván dừng vì giới hạn bước.

## Mã đã bổ sung

- `search/search.py`: DFS, BFS, UCS, A*; `search/searchAgents.py`: trạng thái 4 góc, heuristic tour Manhattan, heuristic MST với khoảng cách mê cung, tìm chấm gần nhất.
- `multiagent/multiAgents.py`: Reflex, Minimax, AlphaBeta, Expectimax và hàm đánh giá; alpha-beta giữ thứ tự hành động và chỉ cắt khi bất đẳng thức nghiêm.
- `reinforcement/valueIterationAgents.py`: value iteration đồng bộ và prioritized sweeping; `qlearningAgents.py`: Q bảng và Q xấp xỉ; `analysis.py`: tham số chính sách.
- `machinelearning/models.py`, `train.py`, `losses.py`: perceptron, hồi quy, MLP chữ số, GRU nhận dạng ngôn ngữ, tích chập và attention có mặt nạ nhân quả.

Các tệp chấm điểm, dữ liệu và động cơ trò chơi của Berkeley được giữ nguyên. Phần mở rộng chỉ thêm các tệp riêng và bọc phép đo khi chạy thí nghiệm.

## Lưu ý về dữ liệu ML

ML chữ số chia 10000 ảnh gốc thành dev 5000 và test 5000 theo mã khung. Dừng sớm dùng dev. Bộ ngôn ngữ có train/dev/test riêng; mã huấn luyện dùng dev trực tiếp vì hàm tên `get_validation_accuracy()` của mã khung thực tế đọc test. Chỉ số test được đo sau khi chọn mô hình.

Phép thử CNN của mã khung dùng 200 ảnh đầu tập train để học và chia 100 ảnh đầu cùng tập thành 50 ảnh dev và 50 ảnh test, có chồng lặp với train. Độ chính xác CNN được tính trên 50 ảnh test này. Do đó con số trong autograder chỉ xác nhận cài đặt và học được mẫu nhỏ; không phải kết quả tổng quát hóa MNIST độc lập.

## Nguồn

- https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj1/
- https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj2/
- https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj3/
- https://inst.eecs.berkeley.edu/~cs188/sp26/projects/proj5/
- https://ai.berkeley.edu/

Mã khung và autograder do UC Berkeley phát triển, chủ yếu bởi John DeNero và Dan Klein, với đóng góp của Brad Miller, Nick Hay và Pieter Abbeel. Giữ bộ bài cho mục đích học tập, không đăng công khai lời giải theo điều kiện ghi trong các tệp nguồn.
