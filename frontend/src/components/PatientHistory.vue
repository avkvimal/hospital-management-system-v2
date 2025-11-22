<template>
  <div>
    <h2>My Appointment History</h2>
    <table>
      <thead>
        <tr>
          <th>Date</th><th>Time</th><th>Doctor</th><th>Status</th>
          <th>Diagnosis</th><th>Prescription</th><th>Notes</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="appt in history" :key="appt.id">
          <td>{{ appt.date }}</td>
          <td>{{ appt.time }}</td>
          <td>{{ appt.doctor }}</td>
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
      const res = await fetch('/api/patient/history?user_id=' + localStorage.getItem('user_id'), {
        headers: { Authorization: localStorage.getItem('token') }
      });
      this.history = await res.json();
    },
    exportCSV() {
      window.open('/api/admin/export/appointments/csv'); // For patient, adjust endpoint if needed
    }
  },
  mounted() { this.fetchHistory(); }
}
</script>
