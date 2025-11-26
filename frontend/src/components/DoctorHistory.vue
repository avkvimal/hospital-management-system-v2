<template>
  <div class="container-fluid py-4">
    <div class="card shadow mb-4">
      <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-primary text-white">
        <h5 class="m-0 fw-bold"><i class="bi bi-clock-history"></i> My Appointment History</h5>
        <button @click="downloadCSV" class="btn btn-sm btn-light text-primary fw-bold">
          <i class="bi bi-download"></i> Export CSV
        </button>
      </div>

      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Date</th>
                <th>Time</th>
                <th>Patient</th>
                <th>Status</th>
                <th>Diagnosis</th>
                <th>Prescription</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="appt in history" :key="appt.appointment_id">
                <td>{{ appt.date }}</td>
                <td>{{ appt.time }}</td>
                <td class="fw-bold">{{ appt.patient_name }}</td>
                <td>
                  <span :class="getStatusBadge(appt.status)">
                    {{ appt.status }}
                  </span>
                </td>
                <td class="text-truncate" style="max-width: 150px;" :title="appt.diagnosis">
                  {{ appt.diagnosis || '-' }}
                </td>
                <td class="text-truncate" style="max-width: 150px;" :title="appt.prescription">
                  {{ appt.prescription || '-' }}
                </td>
              </tr>
              <tr v-if="history.length === 0">
                <td colspan="6" class="text-center text-muted py-4">
                  No past appointments found.
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import axios from 'axios';

export default {
  name: 'DoctorHistory',
  data() {
    return {
      history: []
    };
  },
  methods: {
    // 1. Fetch History
    async fetchHistory() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/doctor/history', {
          headers: { Authorization: this.$store.state.token }
        });
        this.history = res.data;
      } catch (err) {
        console.error("Error loading history", err);
      }
    },

    // 2. Client-Side CSV Export
    downloadCSV() {
      if (this.history.length === 0) {
        alert("No data to export");
        return;
      }

      // Define Headers
      const headers = ['Date', 'Time', 'Patient', 'Status', 'Diagnosis', 'Prescription', 'Notes'];
      
      // Map Data to CSV Format
      const rows = this.history.map(row => [
        row.date,
        row.time,
        `"${row.patient_name}"`, // Quote strings to handle commas in names
        row.status,
        `"${row.diagnosis || ''}"`,
        `"${row.prescription || ''}"`,
        `"${row.notes || ''}"`
      ]);

      // Combine Header + Rows
      const csvContent = [
        headers.join(','), 
        ...rows.map(r => r.join(','))
      ].join('\n');

      // Create Blob and Download
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'my_appointment_history.csv');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },

    // Helper
    getStatusBadge(status) {
      return {
        'booked': 'badge bg-warning text-dark',
        'completed': 'badge bg-success',
        'cancelled': 'badge bg-danger',
        'in_progress': 'badge bg-primary'
      }[status] || 'badge bg-secondary';
    }
  },
  mounted() {
    this.fetchHistory();
  }
}
</script>

<style scoped>
.text-truncate {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>