from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
app = FastAPI()

courses = [
    {"id": 1, "code": "PY101", "name": "Python Basic", "duration": 30, "fee": 3000000},
    {"id": 2, "code": "API101", "name": "FastAPI Basic", "duration": 24, "fee": 2500000},
    {"id": 3, "code": "JV101", "name": "Java Basic", "duration": 40, "fee": 4000000}
]

class CourseSchema(BaseModel):
    code: str = Field(..., min_length=2)
    name: str = Field(..., min_length=2)
    duration: int = Field(..., gt=0)
    fee: int = Field(..., ge=0)

@app.post("/course")
def add_course(course: CourseSchema):
    list_id = [c.get('code') for c in courses]
    new_course = {
        "id": len(courses) + 1,
        "code": course.code.upper(),
        "name": course.name.title(),
        "duration": course.duration,
        "fee": course.fee
    }
    if new_course.get('code').upper() in list_id:
        raise HTTPException(
            status_code=409,
            detail="ID đã tồn tại!"
        )
    courses.append(new_course)
    return {
        "message": "Thêm khóa học thành công!",
        "data": new_course
    }

@app.get("/courses")
def get_courses():
    if len(courses) == 0:
        raise HTTPException(
            status_code=404,
            detail="Hiện danh sách chưa có khóa học nào."
        )
    return {
        "message": "Lấy danh sách khóa học thành công!",
        "data": courses
    }

@app.get("/course/{course_id}")
def get_course_by_id(
    course_id: int = None
):
    if len(courses) == 0:
        raise HTTPException(
            status_code=404,
            detail="Hiện danh sách chưa có khóa học nào."
        )
    curr_course = next((c for c in courses if course_id == c.get('id')), None)
    if not curr_course:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy khóa học!"
        )
    return {
        "message": "Lấy khóa học thành công",
        "data": curr_course
    }


@app.get("/current_courses")
def get_course_by_attribute(
    key_word: Optional[str] = None,
    min_price: Optional[int] = None,
    max_price: Optional[int] = None
):
    filtered_courses = courses
    if len(filtered_courses) == 0:
        raise HTTPException(
            status_code=404,
            detail="Hiện danh sách chưa có khóa học nào."
        )
    if key_word:
        filtered_courses = [
            c for c in filtered_courses 
            if key_word.lower() in c["name"].lower() or key_word.lower() in c["code"].lower()
        ]

    if min_price is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] >= min_price]

    if max_price is not None:
        filtered_courses = [c for c in filtered_courses if c["fee"] <= max_price]

    if not filtered_courses:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy khóa học nào phù hợp với bộ lọc!"
        )

    return {
        "message": "Tìm kiếm và lọc khóa học thành công!",
        "data": filtered_courses
    }

@app.put("/course/{course_id}")
def update_course(course_id: int, course_update: CourseSchema):
    if len(courses) == 0:
        raise HTTPException(
            status_code=400,
            detail="Hiện danh sách chưa có khóa học nào."
        )
    curr_course = next((c for c in courses if course_id == c.get('id')), None)
    if not curr_course:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy khóa học!"
        )
    curr_course.update(course_update.model_dump())
    return {
        "message": "Cập nhật khóa học thành công",
        "data": curr_course
    }

@app.delete("/course/{course_id}")
def delete_course(course_id: int):
    if len(courses) == 0:
        raise HTTPException(
            status_code=400,
            detail="Hiện danh sách chưa có khóa học nào."
        )
    curr_course = next((c for c in courses if course_id == c.get('id')), None)
    if not curr_course:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy khóa học!"
        )
    courses.remove(curr_course)
    return {
        "message": "Xóa khóa học thành công",
        "data": courses
    }