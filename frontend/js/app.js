const API = window.location.origin.replace("3000","5000")

// ===== AUTH =====
async function register(){
  const data = {
    name: document.getElementById("name").value,
    email: document.getElementById("email").value,
    password: document.getElementById("password").value,
    role: document.getElementById("role").value
  }

  let res = await fetch(`${API}/register`,{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify(data)
  })

  let result = await res.json()

  if(res.ok){
    alert("Đăng ký thành công")
  } else {
    alert(result.error || "Đăng ký thất bại")
  }
}

async function login(){
  let res = await fetch(`${API}/login`,{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
      email: email.value.trim(),
      password: password.value.trim()
    })
  })

  let data = await res.json()

  if(res.ok && data.id){
    localStorage.setItem("user", JSON.stringify(data))

    if(data.role === "student"){
      location.href="student.html"
    } else {
      location.href="teacher.html"
    }
  } else {
    alert(data.message || "Sai tài khoản")
  }
}

function logout(){
  localStorage.removeItem("user")
  location.href="login.html"
}

// ===== STUDENT =====
async function loadProfile(){
    let user = JSON.parse(localStorage.getItem("user"))

    let res = await fetch(`${API}/me/${user.id}`)
    let data = await res.json()

    info.innerHTML = `
    <p><b>Tên:</b> ${data.name}</p>
    <p><b>Email:</b> ${data.email}</p>
    <p><b>Role:</b> ${data.role}</p>
    `
}

async function updateProfile(){
  let user = JSON.parse(localStorage.getItem("user"))

  await fetch(`${API}/me/${user.id}`,{
    method:"PUT",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({name:newName.value})
  })

  alert("Đã cập nhật")
  loadProfile()
}

async function loadClasses(){
    let res = await fetch(`${API}/classes`)
    let data = await res.json()

    let html = ""
    data.forEach(c=>{
    html += `
        <tr>
        <td>${c.id}</td>
        <td>${c.name}</td>
        <td><button onclick="join(${c.id})">Tham gia</button></td>
        </tr>
    `
    })

    classes.innerHTML = html
}

async function join(classId){
  let user = JSON.parse(localStorage.getItem("user"))

  await fetch(`${API}/join`,{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
      student_id: user.id,
      class_id: classId
    })
  })

  alert("Đã tham gia lớp")
}

// ===== TEACHER =====
async function loadStudents(){
    let user = JSON.parse(localStorage.getItem("user"))

    let res = await fetch(`${API}/teacher/${user.id}/students`)
    let data = await res.json()

    let html = ""
    data.forEach(s=>{
    html += `
        <tr>
        <td>${s.id}</td>
        <td>${s.name}</td>
        <td><button onclick="removeStudent(${s.id})">Xóa</button></td>
        </tr>
    `
    })

    students.innerHTML = html
}

async function removeStudent(id){
  await fetch(`${API}/remove`,{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
      student_id: id,
      class_id: 1
    })
  })

  loadStudents()
}

async function createClass(){
  let user = JSON.parse(localStorage.getItem("user"))

  let res = await fetch(`${API}/create-class`,{
    method:"POST",
    headers:{"Content-Type":"application/json"},
    body:JSON.stringify({
      name: className.value,
      teacher_id: user.id
    })
  })

  let data = await res.json()

  if(res.ok){
    alert("Tạo lớp thành công")
    loadMyClasses()
  } else {
    alert(data.error)
  }
}

async function loadMyClasses(){
  let user = JSON.parse(localStorage.getItem("user"))

  let res = await fetch(`${API}/teacher/${user.id}/classes`)
  let data = await res.json()

  let html = ""
  data.forEach(c=>{
    html += `
      <tr>
        <td>${c.id}</td>
        <td>${c.name}</td>
      </tr>
    `
  })

  myClasses.innerHTML = html
}