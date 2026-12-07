const studentList = document.getElementById("studentList");
const statusText = document.getElementById("status");

async function LoadStudents() {
    studentList.textContent = "";
    statusText.textContent = "Loading...";

    try {
        const response = await fetch("http://127.0.0.1:8000/students");

        if (!response.ok) {
            throw new Error("Request failed");
        }

        const students = await response.json();

        for (const student of students) {
            const item = document.createElement("li");
            item.textContent = [student.name, "(", student.city, ") - ", student.marks].join("");

            studentList.appendChild(item);
        }

        statusText.textContent = students.length === 0 ? "No students found." : "Students loaded.";
    } catch (error) {
        statusText.textContent = "Cannot load students. Check that the API is running.";
    }
}

document.getElementById("loadBtn").addEventListener("click", LoadStudents);
