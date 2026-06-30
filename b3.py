# Input API nhận vào: Khách hàng gửi lên một Request Body JSON gồm 2 trường: student_id (int) và course_id (int).

# Output khi thành công: Trả về HTTP Status Code 201 Created kèm thông tin phiếu đăng ký mới vừa được tạo.

# Output khi thất bại: Trả về một HTTPException kèm mã lỗi (ví dụ: 400 Bad Request) và thông báo chi tiết:

# Nếu trùng: {"detail": "Student already registered this course"}

# Nếu hết chỗ: {"detail": "Course is full"}

# Nếu không tồn tại môn học/học viên: {"detail": "Student or Course not found"}
# Bước 1: Kiểm tra xem student_id có tồn tại trong danh sách students hay không, và course_id có tồn tại trong danh sách courses hay không. Nếu không, báo lỗi.Bước 2: Duyệt qua danh sách registrations hiện tại. Nếu phát hiện có bản ghi nào chứa đồng thời cả student_id và course_id vừa gửi lên $\rightarrow$ Báo lỗi trùng (Student already registered this course).Bước 3: Đếm xem khóa học có course_id này đã có bao nhiêu lượt đăng ký trong danh sách registrations. So sánh số lượng này với capacity của khóa học đó. Nếu số lượng $\ge$ capacity $\rightarrow$ Báo lỗi đầy chỗ (Course is full).Bước 4: Nếu vượt qua tất cả các bước kiểm tra trên, tạo một dictionary mới với id tự tăng, tiến hành append vào danh sách registrations và trả về kết quả.

# code?
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "name": "Nguyen Van A"},
    {"id": 2, "name": "Tran Thi B"},
    {"id": 3, "name": "Le Van C"}
]

courses = [
    {"id": 1, "name": "FastAPI Basic", "capacity": 2},
    {"id": 2, "name": "Python OOP", "capacity": 2}
]

registrations_list = [
    {"id": 1, "student_id": 1, "course_id": 1},
    {"id": 2, "student_id": 2, "course_id": 1}
]

class RegistrationCreate(BaseModel):
    student_id: int
    course_id: int

@app.post("/registrations", status_code=status.HTTP_201_CREATED)
def create_registration(registration: RegistrationCreate):
    
    student_exists = any(s["id"] == registration.student_id for s in students)
    course_data = next((c for c in courses if c["id"] == registration.course_id), None)
    
    if not student_exists or not course_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student or Course not found"
        )
        
    for r in registrations_list:
        if r["student_id"] == registration.student_id and r["course_id"] == registration.course_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Student already registered this course"
            )
            
    current_enrolled = sum(1 for r in registrations_list if r["course_id"] == registration.course_id)
    
    if current_enrolled >= course_data["capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Course is full"
        )
        
    new_registration = {
        "id": len(registrations_list) + 1,
        "student_id": registration.student_id,
        "course_id": registration.course_id
    }
    
    registrations_list.append(new_registration)
    
    return {
        "message": "Registration created successfully",
        "data": new_registration
    }