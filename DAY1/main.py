from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel

app = FastAPI()

class Student(BaseModel):
    name: str    
    email: str  
    course: str  

class StudentUpdate(BaseModel):
    name: str    | None = None
    email: str   | None = None
    course: str  | None = None

# Default (root) endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to the FastAPI app!"}

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/health")
def health_check():
    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()
            return{
                "status": "success",
                "message": "MySQL connected successfully"
            }

    except mysql.connector.Error as error:
        return{
            "status": "error",
            "message": str(error)
        }

    return {"status": "healthy"}


def get_db_connection():
    # Replace with your actual database connection details
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="student_db"
    )
    return connection

@app.post("/students", status_code=201)
def create_student(student: Student):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        insert into students (name, email, course) values (%s, %s, %s)
    """ 
    values = (student.name, student.email, student.course)
    cursor.execute(query, values)
    connection.commit()
    student_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return {"message": "Student created successfully",
            "student_id": student_id}

@app.patch("/students/{student_id}")
def partial_update_student(student_id: int, student: StudentUpdate):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "SELECT id FROM students WHERE id = %s"
    cursor.execute(query, (student_id,))

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()
        raise HTTPException(status_code=404, detail="Student not found")

    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name, student_id)
        )

    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email, student_id)
        )

    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course = %s WHERE id = %s",
            (student.course, student_id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student partially updated successfully",
        "student_id": student_id
    }


#to delete a student
@app.delete("/students/{student_id}")   
def delete_student(student_id: int):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = "SELECT id FROM students WHERE id = %s"
    cursor.execute(query, (student_id,))

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()
        raise HTTPException(status_code=404, detail="Student not found")

    cursor.execute("DELETE FROM students WHERE id = %s", (student_id,))
    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }