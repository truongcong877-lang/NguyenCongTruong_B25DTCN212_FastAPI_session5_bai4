"""
Phần 1:
1. PHÂN TÍCH INPUT/OUTPUT

* Input bài toán là gì?
  - Path Parameter: 'product_id' (int) - ID của sản phẩm cần cập nhật thông tin.
  - Request Body: JSON chứa các thông tin thay đổi gồm:
    + code (str): Mã sản phẩm mới.
    + name (str): Tên sản phẩm mới.
    + price (float): Giá bán mới.
    + stock (int): Số lượng tồn kho mới.

* Output khi thành công trả về kết quả gì?
  - Trả về HTTP Status Code: 200 OK.
  - Response Body: Trả về thông tin chi tiết của sản phẩm sau khi đã được cập nhật thành công.

* Output khi thất bại trả về kết quả gì?
  - Trả về HTTPException kèm các mã lỗi và thông báo tương ứng:
    + Nếu product_id không tồn tại: Trả về lỗi 404 Not Found kèm `{"detail": "Product not found"}`.
    + Nếu mã code bị trùng với sản phẩm khác: Trả về lỗi 400 Bad Request kèm `{"detail": "Product code already exists"}`.
    + Nếu dữ liệu không thỏa mãn quy tắc nghiệp vụ (name rỗng, price <= 0, stock < 0): Trả về lỗi 400 Bad Request.


2. ĐỀ XUẤT TỐI THIỂU 2 GIẢI PHÁP

* Giải pháp 1: Duyệt mảng (List)
  - Mô tả: Giữ nguyên cấu trúc dữ liệu `products` là một mảng chứa các dictionary. 
  - Hướng xử lý: 
    + Dùng vòng lặp `for` chạy qua từng phần tử trong list `products` để tìm kiếm sản phẩm có `id == product_id`. Nếu không thấy thì báo lỗi 404.
    + Chạy tiếp một vòng lặp `for` khác để kiểm tra xem có sản phẩm nào khác (`p["id"] != product_id`) đang sở hữu mã `code` định cập nhật hay không. Nếu có thì báo lỗi 400.
    + Nếu hợp lệ, ghi đè trực tiếp các thuộc tính mới vào dictionary đó trong mảng.

* Giải pháp 2: Chuyển đổi dữ liệu sang dạng Dictionary (Key-Value)
  - Mô tả: Tổ chức lại hoặc ánh xạ dữ liệu `products` thành một Dictionary tổng, trong đó Key chính là `product_id` (ví dụ: `products_dict = {1: {...}, 2: {...}}`).
  - Hướng xử lý:
    + Sử dụng cú pháp kiểm tra trực tiếp `if product_id not in products_dict:` để xác định sản phẩm có tồn tại hay không. Nếu không, lập tức ném lỗi 404 (Không cần chạy vòng lặp).
    + Để kiểm tra trùng mã `code`, duyệt qua các value của `products_dict` bằng vòng lặp để so sánh trùng mã.
    + Nếu hợp lệ, cập nhật trực tiếp qua Key: `products_dict[product_id].update(...)`.

Phần
BẢNG SO SÁNH HAI GIẢI PHÁP:

| Tiêu chí          | Giải pháp 1: Duyệt list              | Giải pháp 2: Dùng dict                   |
|-------------------|--------------------------------------|------------------------------------------|
| Tốc độ tìm kiếm   | Chậm hơn vì phải duyệt tuần tự (O(N))| Rất nhanh khi tìm theo ID nhờ Key (O(1)) |
| Bộ nhớ            | Tiết kiệm, giữ nguyên mảng gốc       | Tốn thêm một chút bộ nhớ để tạo cấu trúc |
| Dễ hiểu          | Rất dễ hiểu, mộc mạc, phù hợp cơ bản | Cần hiểu cách hoạt động của Key-Value    |
| Dễ bảo trì        | Khó bảo trì khi dữ liệu phình to    | Dễ mở rộng và tối ưu hiệu năng tốt hơn   |
| Bối cảnh phù hợp  | Danh sách ít phần tử, dữ liệu nhỏ    | Hệ thống lớn, truy vấn tìm kiếm liên tục |

KẾT LUẬN LỰA CHỌN:
- Với bối cảnh bài toán hiện tại (Dữ liệu mẫu ban đầu là một List `products` có sẵn), để giữ tính nhất quán, 
  mã nguồn mạch lạc, dễ hiểu theo đúng các bài tập trước và không làm thay đổi cấu trúc mảng tĩnh ban đầu, 
  chúng ta sẽ **Lựa chọn Giải pháp 1 (Duyệt list)** để triển khai code.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5}
]

class ProductUpdate(BaseModel):
    code: str
    name: str
    price: float
    stock: int


@app.put("/products/{product_id}")
def update_product(product_id: int, product_data: ProductUpdate):
    
    target_product = None
    for p in products:
        if p["id"] == product_id:
            target_product = p
            break
            
    if not target_product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
        
    if not product_data.name.strip():
        raise HTTPException(status_code=400, detail="Name cannot be empty")
    if product_data.price <= 0:
        raise HTTPException(status_code=400, detail="Price must be greater than 0")
    if product_data.stock < 0:
        raise HTTPException(status_code=400, detail="Stock must be greater than or equal to 0")

    is_code_dup = any(p["code"] == product_data.code and p["id"] != product_id for p in products)
    
    if is_code_dup:
        raise HTTPException(
            status_code=400,
            detail="Product code already exists"
        )

    target_product["code"] = product_data.code
    target_product["name"] = product_data.name
    target_product["price"] = product_data.price
    target_product["stock"] = product_data.stock
    
    return target_product