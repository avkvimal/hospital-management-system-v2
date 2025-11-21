<template>
    <div>
        <form @submit.prevent="login">
            <input type="text" v-model="username" placeholder="username" required />
            <input type ="password" v-model="password" placeholder="password" required />
            <button type="submit">Login</button>
            <div v-if="error">{{ error }}</div>
        </form>
        <p>Don't have an account? <router-link to="/register">Register</router-link></p>
    </div>
</template>

<script>
export default {
    data() {
        return { username: '', password: '', error: '' }
    },
    methods: {
        async login() {
            try {
                const res = await fetch('/api/login', {
                    method: 'POST',
                    headders: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ username: this.username, password: this.password })
                });
                const data = await res.json();
                if (res.ok) {
                    localStorage.setItem('token', data.token);
                    this.$router.push(`/dashboard/${data.role}`);
                } else {
                    this.error = data.msg;
                }
            } catch (err) {
                    this.error = 'Server error';
            }
        }
    }
}
</script>