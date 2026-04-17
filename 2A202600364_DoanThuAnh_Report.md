#  Delivery Checklist — Day 12 Lab Submission

> **Student Name:** Đoàn Thư Ánh
> **Student ID:** 2A202600364 
> **Date:** 17/04/2026

---

##  Submission Requirements

Submit a **GitHub repository** containing:

### 1. Mission Answers (40 points)

Create a file `MISSION_ANSWERS.md` with your answers to all exercises:

```markdown
# Day 12 Lab - Mission Answers

## Part 1: Localhost vs Production

### Exercise 1.1: Anti-patterns found
1. API key hardcode trong code
2. Không có health check endpoint
3. Debug mode bật cứng
4. Không xử lý SIGTERM gracefully
5. Config không đến từ environment
...

### Exercise 1.3: Comparison table
| Feature | Basic (❌) | Advanced (✅) | Why Important? |
|---------|------------|---------------|----------------|
| Config | Hardcode trong code | Đọc từ env vars | Dễ dàng thay đổi cấu hình mà không cần sửa code/build lại |
| Secrets | api_key = "sk-abc123" | os.getenv("OPENAI_API_KEY") | Bảo mật, tránh lộ thông tin nhạy cảm trên hệ thống quản lý mã nguồn |
| Port | Cố định 8000 | Từ PORT env var | Phù hợp với nhiều môi trường triển khai (Cloud/PaaS) yêu cầu gán port động |
| Health check | Không có | GET /health | Hỗ trợ Load Balancer/Orchestrator giám sát trạng thái ứng dụng |
| Shutdown | Tắt đột ngột | Graceful — hoàn thành request hiện tại | Đảm bảo tính nhất quán dữ liệu và trải nghiệm người dùng không bị ngắt quãng |
| Logging | print() | Structured JSON logging | Dễ dàng thu thập, truy vấn và phân tích lỗi tập trung trong môi trường production |

## Part 2: Docker

### Exercise 2.1: Dockerfile questions
1. Base image: `python:3.11-slim`
2. Working directory: `/app`
3. Tại sao COPY requirements.txt trước?: Để tối ưu hóa việc cache layer của Docker. Nếu `requirements.txt` không đổi, Docker sẽ sử dụng layer đã cache cho việc cài đặt dependencies, giúp giảm thời gian build khi mã nguồn thay đổi.
4. CMD vs ENTRYPOINT: `ENTRYPOINT` quy định lệnh chính sẽ chạy và khó bị ghi đè, trong khi `CMD` cung cấp tham số mặc định cho lệnh đó (hoặc lệnh mặc định) và có thể dễ dàng bị thay thế khi chạy container.

### Exercise 2.3: Image size comparison
- Develop: 1.66 GB
- Production: 424 MB
- Difference: ~74.5%

## Part 3: Cloud Deployment

- URL: https://lab12-production-954a.up.railway.app/
- Screenshot: sceenshots/Ảnh chụp màn hình 2026-04-17 174920.png

## Part 4: API Security

### Exercise 4.1: API Key authentication
1. **API key được check ở đâu?**
   - API key được kiểm tra tại middleware hoặc dependency injection trong FastAPI (file `app/auth.py`).
2. **Điều gì xảy ra nếu sai key?**
   - Trả về lỗi `401 Unauthorized`.
3. **Làm sao rotate key?**
   - Thay đổi biến môi trường `AGENT_API_KEY` trong `.env`.

Test result: ![API Key Test Result](sceenshots/Ảnh%20chụp%20màn%20hình%202026-04-17%20181315.png)

### Exercise 4.2: JWT authentication (Advanced)
- **Flow:** User đăng nhập -> Nhận JWT -> Gửi JWT trong Header Authorization Bearer cho các request sau.

Result: ![JWT Test Result 1](sceenshots/Ảnh%20chụp%20màn%20hình%202026-04-17%20182952.png)
![JWT Test Result 2](sceenshots/Ảnh%20chụp%20màn%20hình%202026-04-17%20183157.png)

### Exercise 4.3: Rate limiting
- **Algorithm:** Sliding Window dùng Redis Sorted Sets.
- **Limit:** 10 requests/minute.

Result: ![Rate Limiting Test Result](sceenshots/Ảnh%20chụp%20màn%20hình%202026-04-17%20183244.png)

### Exercise 4.4: Cost guard implementation
```python
def check_budget(user_id: str, estimated_cost: float) -> bool:
    month_key = datetime.now().strftime("%Y-%m")
    key = f"budget:{user_id}:{month_key}"
    current = float(r.get(key) or 0)
    if current + estimated_cost > 10: return False
    r.incrbyfloat(key, estimated_cost)
    return True
```

**Cách hoạt động:**

- Tạo key theo dạng: `budget:{user_id}:{YYYY-MM}` → mỗi user mỗi tháng có 1 “tài khoản” riêng.
- Lấy tổng chi tiêu hiện tại từ Redis (`current`), nếu chưa có thì = 0.
- Kiểm tra: `current + estimated_cost > 10`
  - Nếu vượt → trả về `False` (không cho dùng tiếp).
  - Nếu chưa vượt:
    - Cộng thêm chi phí vào Redis bằng `INCRBYFLOAT`.
    - Set TTL ~32 ngày để tự reset sang tháng mới.
- Trả về `True` nếu còn budget.

**Tóm lại:** Redis được dùng như một “bộ nhớ đếm tiền theo tháng” cho từng user.

## Part 5: Scaling & Reliability

### Exercise 5.1: Health checks
- Implement `/health` (Liveness) và `/ready` (Readiness check Redis).

**Chi tiết:**

- **`/health`:** Chỉ kiểm tra app còn chạy không → luôn trả `200 OK` nếu process sống. (Không cần DB/Redis).
- **`/ready`:** Kiểm tra app có sẵn sàng nhận request không → check DB, Redis...
  - OK → `200`
  - Lỗi → `503`

**Tóm lại:**
- `health` = “còn sống không?”
- `ready` = “dùng được chưa?”

### Exercise 5.2: Graceful shutdown
- Handle `SIGTERM` để hoàn thành request trước khi tắt.

Result: ![Graceful Shutdown Result](sceenshots/Ảnh%20chụp%20màn%20hình%202026-04-17%20183854.png)

### Exercise 5.3: Stateless design
- Chuyển `conversation_history` từ memory sang Redis để hỗ trợ scaling.

**Chi tiết:**

- Vì nếu để state trong RAM thì mỗi server (instance) sẽ có dữ liệu riêng → lệch nhau.

**Ví dụ:**
- User chat với instance A → history nằm ở A.
- Request sau lại vào instance B → B không có history → mất dữ liệu.

**Khi scale nhiều instance:**
- Memory không chia sẻ được.
- Dữ liệu bị “mỗi nơi một kiểu”.

**Còn dùng Redis:**
- Tất cả instance dùng chung 1 nguồn state.
- Dữ liệu đồng bộ, không bị mất khi load balance.

**Tóm lại:**
- `stateless` = không giữ data trong RAM để hệ thống scale ổn định.

---


---

### 3. Service Domain Link


```markdown
# Deployment Information

## Public URL
https://lab12-production-954a.up.railway.app/

## Platform
Railway 

## Screenshots
- [Deployment dashboard](sceenshots/Ảnh chụp màn hình 2026-04-17 174920.png)
```





