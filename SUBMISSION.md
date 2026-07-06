# Hướng Dẫn Nộp Bài - Lab #28: Full Platform Integration Sprint

## Yêu Cầu Nộp Bài

**Full AI infrastructure platform demo** - từ data ingestion đến model serving với full observability.

## Các Artifacts Cần Nộp

### 1. Source Code
- Folder `lab28/` hoàn chỉnh với tất cả files
- Tất cả integration scripts hoạt động
- Prefect flows đã deploy và schedule

### 2. Screenshots Demo
Chụp màn hình các bước:
- Prefect UI: http://localhost:4200 (flow đang chạy)
- API Gateway call: `curl http://localhost:8000/health`
- Grafana dashboard: http://localhost:3000

### 3. Kết Quả Smoke Tests
Chạy và chụp màn hình kết quả:
```bash
cd lab28
pytest smoke-tests/ -v
```
Kỳ vọng: 5/5 tests passing

### 4. Production Readiness Score
```bash
python scripts/production_readiness_check.py
```
Kỳ vọng: Score >80%

### 5. Documentation
- `README.md` giải thích cách:
  - Start platform: `docker compose up -d`
  - Deploy Prefect flows
  - Run smoke tests
  - Access dashboards (Grafana:3000, Prometheus:9090, Prefect:4200)

## Định Dạng Nộp Bài

Tạo Repo GitHub chứa:
```
lab28_submission_[student_id]
├── lab28/                    # Source code hoàn chỉnh
│   ├── docker-compose.yml
│   ├── prefect/flows/
│   ├── scripts/
│   ├── api-gateway/
│   └── monitoring/
├── screenshots/              # Screenshots demo
│   ├── prefect_ui.png
│   ├── api_gateway.png
│   └── grafana_dashboard.png
├── smoke_tests_results.png   # Screenshot kết quả pytest
├── production_readiness.png  # Screenshot readiness score
└── README.md                # Hướng dẫn setup
```

## Địa Điểm Nộp
Nộp link repo GitHub qua LMS

## Tiêu Chí Chấm Điểm

| Tiêu Chí | Trọng Số | Mô Tả |
|----------|----------|-------|
| Integration Completeness | 40% | Tất cả 10 integration points hoạt động, data flow end-to-end |
| Observability | 25% | Logs, metrics, traces hiển thị; alerts configured |
| Performance | 20% | Latency trong SLO; load tested; không có memory leaks |
| Architecture Quality | 15% | Clean separation, GitOps config, documented decisions |

## Các Vấn Đề Cần Tránh

- Config drift giữa các environments
- Thiếu error handling tại integration points
- Monitoring coverage không hoàn chỉnh
- Không có rollback strategy
- Demo không test trước khi nộp

## 5 Câu Hỏi Cần Trả Lời Khi Nộp

1. **Phân tích các trade-offs trong thiết kế kiến trúc AI platform của bạn. Bạn đã cân bằng giữa performance, reliability, và maintainability như thế nào?**
   - **Performance vs. Cost/Complexity**: Chạy các mô hình LLM lớn (Qwen 7B) yêu cầu hạ tầng GPU đắt đỏ. Bằng cách tách phần suy luận (vLLM) lên Kaggle GPU và kết nối qua Cloudflare/Ngrok, chúng ta đạt hiệu năng suy luận tốt với chi phí bằng $0. Trade-off ở đây là độ trễ mạng (network latency) cao hơn một chút do khoảng cách địa lý.
   - **Reliability vs. Simplicity**: Tích hợp Feast (Redis) làm Feature Store và Qdrant làm Vector Database giúp tối ưu hóa đáng kể tốc độ truy xuất dữ liệu RAG (chỉ mất vài ms). Việc này tăng reliability và hiệu năng của hệ thống dưới tải lớn nhưng làm tăng độ phức tạp khi quản lý nhiều cơ sở dữ liệu.
   - **Maintainability**: Docker Compose giúp đóng gói toàn bộ dịch vụ local thành một stack thống nhất, ngăn ngừa lỗi cấu hình môi trường ("máy tôi chạy được nhưng máy bạn thì không"). Prefect điều phối các luồng công việc tự động giúp giám sát và xử lý lỗi (retry) cực kỳ trực quan và dễ bảo trì.

2. **Trong kiến trúc hybrid (Local + Kaggle), bạn xử lý ngắt kết nối giữa local và Kaggle như thế nào? Có cơ chế fallback không?**
   - **Xử lý Timeout & Network Drops**: Khi API Gateway cục bộ gọi vLLM hoặc Embedding trên Kaggle và bị ngắt kết nối (hoặc quá 30 giây không phản hồi), hệ thống sẽ kích hoạt khối `try-except` để tránh làm sập luồng chính.
   - **Cơ chế Fallback**:
     - *Đối với LLM*: API Gateway trả về thông báo lỗi thân thiện cho người dùng ("Hệ thống suy luận hiện đang quá tải, vui lòng thử lại sau") hoặc fallback sang một LLM dự phòng chạy local nhẹ hơn (ví dụ: Qwen 1.5B qua Ollama).
     - *Đối với Embedding*: Khi không thể gọi Embedding model trên Kaggle để vector hóa truy vấn mới, hệ thống có thể tạm thời hạ cấp xuống tìm kiếm từ khóa truyền thống (như BM25) trên cơ sở dữ liệu local để lấy ngữ cảnh thô thay thế cho RAG.

3. **Giải thích cách event-driven architecture với Kafka giúp decouple các components trong AI platform của bạn.**
   - **Cô lập Luồng Ghi & Đọc (Decoupling Producers & Consumers)**: API Gateway hoặc các agent thu thập dữ liệu chỉ việc đẩy dữ liệu thô vào Kafka topic `data.raw` rồi phản hồi ngay lập tức cho client. Họ không cần biết dữ liệu đó khi nào sẽ được xử lý hay lưu trữ ở đâu.
   - **Khả năng chịu tải (Buffering & Backpressure)**: Nếu Prefect Worker hoặc Delta Lake bị dừng hoặc quá tải, dữ liệu thô vẫn nằm an toàn trong hàng đợi của Kafka. Khi hệ thống xử lý hoạt động trở lại, Prefect sẽ tiếp tục tiêu thụ dữ liệu từ vị trí (offset) đã lưu mà không làm mất mát bất kỳ bản ghi nào.
   - **Khả năng Mở rộng độc lập**: Chúng ta có thể dễ dàng thêm mới các Consumer (ví dụ: service phát hiện gian lận, service phân tích real-time) cùng lắng nghe topic `data.raw` mà không cần sửa đổi bất kỳ dòng code nào ở phía Producer (API Gateway).

4. **Bạn đã implement observability như thế nào? Logs, metrics, và traces được thu thập và visualized ra sao?**
   - **Metrics (Prometheus & Grafana)**:
     - API Gateway sử dụng `prometheus-fastapi-instrumentator` để tự động thu thập và expose metrics (số lượng request, thời gian phản hồi, mã trạng thái HTTP) qua endpoint `/metrics`.
     - Prometheus định kỳ cào (scrape) dữ liệu từ API Gateway, Kafka, và Prefect Orion.
     - Grafana truy vấn Prometheus để hiển thị các biểu đồ trực quan (Request rate, P95 Latency, Error Rate, Kafka Consumer Lag).
   - **Logs**: Mọi container đều xuất log tiêu chuẩn ra stdout/stderr, được docker-compose lưu trữ tập trung để dễ dàng xem nhanh bằng lệnh `docker compose logs <service>`.
   - **Traces (LangSmith)**:
     - Tích hợp SDK của LangSmith vào API Gateway giúp ghi vết tự động (trace) toàn bộ chuỗi cuộc gọi trong một request chat (nhận query -> tìm kiếm vector -> gọi vLLM suy luận -> trả kết quả).
     - Giúp nhà phát triển phân tích chính xác từng bước tốn bao nhiêu thời gian và số lượng token tiêu thụ.

5. **Nếu một service trong stack (ví dụ: Qdrant hoặc Kafka) bị crash, hệ thống của bạn sẽ xử lý như thế nào? Có graceful degradation không?**
   - **Graceful Degradation (Suy giảm chức năng mượt mà)**:
     - *Khi Qdrant (Vector DB) crash*: API Gateway nhận diện lỗi kết nối đến Qdrant, ghi nhận vào logs/metrics, và tự động bỏ qua bước lấy ngữ cảnh RAG. Lúc này, API Gateway sẽ gửi trực tiếp câu hỏi gốc của người dùng tới LLM để suy luận mà không có ngữ cảnh bổ trợ (bỏ chế độ RAG). Người dùng vẫn nhận được câu trả lời (dù kém chính xác hơn) thay vì bị lỗi 500.
     - *Khi Kafka crash*: Hệ thống ingest dữ liệu mới tạm thời ngừng hoạt động và báo lỗi, nhưng API Gateway phục vụ người dùng chat vẫn hoạt động bình thường 100% vì dữ liệu cũ đã được lưu trữ sẵn trong Qdrant và Redis trước đó.
     - *Khi Feast (Redis) crash*: Hệ thống bỏ qua bước đính kèm metadata/features bổ trợ và tiếp tục thực hiện chat RAG cơ bản.

## Câu Hỏi Thêm?
Liên hệ giảng viên qua LMS hoặc office hours.
