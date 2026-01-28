# Sơ đồ Quy trình Nghiệp vụ (Business Flow Diagram) - Nhóm 2

## 1. Lưu đồ Tổng quan (Swimlane Diagram)

```mermaid
sequenceDiagram
    participant NV as Nhân viên
    participant QL as Quản lý (HR)
    participant CC as Chấm công (Máy/App)
    participant HT as Hệ thống (Odoo)
    participant AI as Trợ lý Ảo (AI)
    participant EXT as Telegram/Zalo

    Note over NV, EXT: Quy trình 1: Chấm công & Ghi nhận
    NV->>CC: Check-in / Check-out
    CC-->>HT: Đồng bộ dữ liệu chấm công
    HT->>HT: Tính toán giờ làm, đi muộn/về sớm

    Note over NV, EXT: Quy trình 2: Tính Lương (Cuối tháng)
    QL->>HT: Tạo Bảng lương tháng
    HT->>HT: Tự động lấy dữ liệu chấm công
    HT->>HT: Tự động tính Phạt & Thực lĩnh
    QL->>HT: Xác nhận (Confirm)
    
    Note over NV, EXT: Quy trình 3: Tiện ích mở rộng (Level 3)
    par Thông báo
        HT->>EXT: Gửi tin nhắn: "Lương tháng X đã có!"
        EXT-->>NV: Nhận thông báo trên điện thoại
    and Giải trình
        NV->>HT: Xem bảng lương & Hỏi AI
        HT->>AI: Gửi dữ liệu lương
        AI-->>HT: Trả về văn bản giải thích chi tiết
        HT-->>NV: Hiển thị giải trình (Tại sao bị trừ tiền...)
    end
```

## 2. Mô tả chi tiết

1.  **Quản lý Nhân sự (HRM)**: Dữ liệu gốc. Tạo hồ sơ nhân viên, thiết lập Lương cơ bản và Telegram Chat ID.
2.  **Chấm công (Attendance)**:
    *   Nhân viên thực hiện Check-in/Check-out.
    *   Hệ thống ghi nhận thời gian và tự động tính toán số phút đi muộn (nếu có).
3.  **Tính lương (Payroll)**:
    *   Chọn tháng tính lương.
    *   Hệ thống tự động gom dữ liệu chấm công của tháng đó.
    *   **Công thức**: `Thực lĩnh` = `Lương cơ bản` + `Phụ cấp` - `Phạt đi muộn`.
4.  **Tính năng nâng cao**:
    *   **AI**: Tự động viết đoạn văn giải thích cách tính lương cho nhân viên hiểu.
    *   **Telegram**: Tự động bắn tin nhắn thông báo khi lương được xác nhận.
