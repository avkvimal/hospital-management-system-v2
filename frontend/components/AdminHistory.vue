<template>
  <div>
    <h2>All Appointments History</h2>
    <table>
      <thead>
        <tr>
          <th>ID</th><th>Date</th><th>Time</th><th>Department</th>
          <th>Doctor</th><th>Patient</th><th>Status</th>
          <th>Diagnosis</th><th>Prescription</th><th>Notes</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="appt in history" :key="appt.appointment_id">
          <td>{{ appt.appointment_id }}</td>
          <td>{{ appt.date }}</td>
          <td>{{ appt.time }}</td>
          <td>{{ appt.department }}</td>
          <td>{{ appt.doctor_code }}</td>
          <td>{{ appt.patient_name }}</td>
          <td>{{ appt.status }}</td>
          <td>{{ appt.diagnosis }}</td>
          <td>{{ appt.prescription }}</td>
          <td>{{ appt.notes }}</td>
        </tr>
      </tbody>
    </table>
    <button @click="exportCSV">Export CSV</button>
  </div>
</template>

<script>
export default {
  data() { return { history: [] }; },
  methods: {
    async fetchHistory() {
      const res = await fetch('/api/admin/appointments/history', {
        headers: { Authorization: localStorage.getItem('token') }
      });
      this.history = await res.json();
    },
    exportCSV() {
      window.open('/api/admin/export/appointments/csv');
    }
  },
  mounted() { this.fetchHistory(); }
}
</script>
