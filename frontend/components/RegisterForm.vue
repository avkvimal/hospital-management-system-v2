<template>
    <div>
        <form @submit.prevent="register">
            <input v-model="username" placeholder="Username" required />
            <input v-model="name" placeholder="Full Name" required />
            <input v-model="email" placeholder="E-Mail" required />
            <input v-model="password" type="password" placeholder="Password" required />
            <input v-model="mobile" placeholder="Mobile" required />
            <input v-model="address" placeholder="Address" />
            <input v-model="pin_code" placeholder="Pin Code" required />
            <button type="submit">Register</button>
            <div v-if="error">{{ error }}</div>
        </form>
        <p>Already have an account? <router-link to="/login">Login</router-link></p>
    </div>
</template>

<script>
export default {
    data() {
        return { username: '', name: '', email: '', password: '', mobile: '', address: '', pin_code: '', error: '' }
    },
    methods: {
        async register() {
            try {
                const res = await fetch('api/register', {
                    methods: 'POST',
                    headers: { 'Content-Type': 'application/json '},
                    body: JSON.stringify({
                        username: this.username,
                        name: this.name,
                        email: this.email,
                        password: this.password,
                        mobile: this.mobile,
                        address: this.address,
                        pin_code: this.pin_code
                    })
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