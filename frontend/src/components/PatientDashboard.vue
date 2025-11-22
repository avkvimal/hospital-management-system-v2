<template>
  <div>
    <h2>Welcome</h2>
    <div>
      <h3>Departments</h3>
      <ul>
        <li v-for="dept in departments" :key="dept.id">
          {{ dept.name }}
          <button @click="searchDoctors(dept.id)">Show Doctors</button>
        </li>
      </ul>
    </div>
    <div v-if="doctors.length">
      <h3>Doctors</h3>
      <ul>
        <li v-for="doc in doctors" :key="doc.id">
          {{ doc.doctor_code }} ({{ doc.specialization }}) - 
          <span v-if="doc.is_available">Available</span>
          <button @click="showBookingForm(doc)">Book</button>
        </li>
      </ul>
    </div>
    <div>
      <h3>Upcoming Appointments</h3>
      <ul>
        <li v-for="appt in appointments" :key="appt.id">
          {{ appt.doctor_name }} ({{ appt.department }}), {{ appt.date }} at {{ appt.time }} [{{ appt.status }}]
          <button v-if="appt.status === 'booked'" @click="cancelAppointment(appt.id)">Cancel</button>
        </li>
      </ul>
    </div>
    <!-- Add booking/modal/profile update forms here -->
  </div>
</template>

<script>
export default {
  data() {
    return {
      departments: [],
      doctors: [],
      appointments: []
    }
  },
  methods: {
    async fetchDashboard() {
      const res = await fetch('/api/patient/dashboard?user_id=' + localStorage.getItem('user_id'), {
        headers: { Authorization: localStorage.getItem('token') }
      });
      const data = await res.json();
      this.departments = data.departments;
      this.appointments = data.appointments;
    },
    async searchDoctors(departmentId) {
      const res = await fetch(`/api/patient/doctors/search?department_id=${departmentId}`, {
        headers: { Authorization: localStorage.getItem('token') }
      });
      this.doctors = await res.json();
    },
    async cancelAppointment(id) {
      await fetch(`/api/patient/appointment/${id}/cancel`, {
        method: 'PUT',
        headers: { Authorization: localStorage.getItem('token') }
      });
      this.fetchDashboard();
    }
  },
  mounted() { this.fetchDashboard(); }
}
</script>
