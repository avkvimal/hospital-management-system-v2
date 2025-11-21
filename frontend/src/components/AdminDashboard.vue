<template>
  <div>
    <h2>Welcome Admin</h2>
    <div>Total Doctors: {{ stats.total_doctors }}</div>
    <div>Total Patients: {{ stats.total_patients }}</div>
    <div>Total Appointments: {{ stats.total_appointments }}</div>

    <div>
      <h3>Search Doctors</h3>
      <input v-model="docSearch" @input="searchDoctors" placeholder="Doctor name or specialization" />
      <ul>
        <li v-for="doc in doctors" :key="doc.id">
          {{ doc.name }} ({{ doc.specialization }}) <button @click="removeDoctor(doc.id)">Remove</button>
        </li>
      </ul>
    </div>

    <div>
      <h3>Search Patients</h3>
      <input v-model="patientSearch" @input="searchPatients" placeholder="Patient name, email, or mobile" />
      <ul>
        <li v-for="patient in patients" :key="patient.id">
          {{ patient.name }} ({{ patient.email }}) <button @click="removePatient(patient.id)">Remove</button>
        </li>
      </ul>
    </div>

    <div>
      <h3>Add Doctor</h3>
      <!-- Form for adding doctor fields shown here -->
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      stats: { total_doctors: 0, total_patients: 0, total_appointments: 0 },
      docSearch: '',
      patientSearch: '',
      doctors: [],
      patients: []
    }
  },
  methods: {
    async fetchStats() {
      const res = await fetch('/api/admin/dashboard', { headers: { Authorization: localStorage.getItem('token') } });
      this.stats = await res.json();
    },
    async searchDoctors() {
      const res = await fetch(`/api/admin/doctors/search?q=${this.docSearch}`, { headers: { Authorization: localStorage.getItem('token') } });
      this.doctors = await res.json();
    },
    async searchPatients() {
      const res = await fetch(`/api/admin/patients/search?q=${this.patientSearch}`, { headers: { Authorization: localStorage.getItem('token') } });
      this.patients = await res.json();
    },
    async removeDoctor(id) {
      await fetch(`/api/admin/doctor/${id}`, { method: 'DELETE', headers: { Authorization: localStorage.getItem('token') } });
      this.searchDoctors();
    },
    async removePatient(id) {
      await fetch(`/api/admin/patient/${id}`, { method: 'DELETE', headers: { Authorization: localStorage.getItem('token') } });
      this.searchPatients();
    }
  },
  mounted() {
    this.fetchStats();
  }
}
</script>
