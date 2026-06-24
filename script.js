const regBtn = document.getElementById('regBtn');
const loginBtn = document.getElementById('loginBtn');
const resultMsg = document.getElementById('result-msg');

// 注册逻辑
const handleRegister = async () => {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;
    const age = document.getElementById('age').value;

    if (!username || !password || !age) {
        alert("请填写完整信息");
        return;
    }

    const payload = {
        username,
        password,
        age: parseInt(age)
    };

    try {
        const response = await fetch("http://127.0.0.1:8000/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (response.ok) {
            resultMsg.innerText = `注册成功，您的用户ID是:${result.id}`;
            resultMsg.style.color = "green";
        } else {
            resultMsg.innerText = `注册失败: ${result.msg || '未知错误'}`;
            resultMsg.style.color = "red";
        }

    } catch (error) {
        console.error("请求错误", error);
        resultMsg.innerText = "无法连接服务器，请检查后端是否开启";
        resultMsg.style.color = "red";
    }
}

// 登录逻辑
const handleLogin = async () => {
    const username = document.getElementById('username').value;
    const password = document.getElementById('password').value;

    if (!username || !password) {
        alert("请填写用户名和密码");
        return;
    }

    const payload = {
        username,
        password,
        age: 0 // 后端 UserUpdate 模型需要 age，登录时传个默认值
    };

    try {
        const response = await fetch("http://127.0.0.1:8000/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const result = await response.json();

        if (response.ok && result.msg === "登录成功，欢迎回来") {
            resultMsg.innerText = `登录成功！欢迎 ${result.user_info}`;
            resultMsg.style.color = "green";
            localStorage.setItem("access_token", result.access_token); // 存储JWT令牌
        } else {
            resultMsg.innerText = `登录失败: ${result.msg}`;
            resultMsg.style.color = "red";
        }


    } catch (error) {
        console.error("请求错误", error);
        resultMsg.innerText = "无法连接服务器，请检查后端是否开启";
        resultMsg.style.color = "red";
    }
}

// 绑定事件（先判断元素是否存在，防止报错）
if (regBtn) {
    regBtn.addEventListener('click', handleRegister);
}

if (loginBtn) {
    loginBtn.addEventListener('click', handleLogin);
}