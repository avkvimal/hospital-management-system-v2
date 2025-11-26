<template>
  <div class="container-fluid py-4">
    <div class="card shadow mb-4">
      
      <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-info text-white">
        <h5 class="m-0 fw-bold"><i class="bi bi-file-medical"></i> My Medical History</h5>
        
        <div>
          <button @click="downloadCSV" class="btn btn-sm btn-light text-info fw-bold me-2">
            <i class="bi bi-download"></i> Export CSV
          </button>
          <router-link to="/patient" class="btn btn-sm btn-light text-info fw-bold">
            <i class="bi bi-arrow-left"></i> Back
          </router-link>
        </div>
      </div>

      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Date</th>
                <th>Doctor</th>
                <th>Status</th>
                <th>Diagnosis</th>
                <th>Prescription</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="appt in history" :key="appt.id">
                <td style="min-width: 120px;">
                  <div class="fw-bold">{{ appt.date }}</div>
                  <small class="text-muted">{{ appt.time }}</small>
                </td>
                <td>{{ appt.doctor }}</td>
                <td>
                  <span :class="getStatusBadge(appt.status)">
                    {{ appt.status }}
                  </span>
                </td>
                <td>{{ appt.diagnosis || '-' }}</td>
                <td>{{ appt.prescription || '-' }}</td>
                <td class="small text-muted">{{ appt.notes || '-' }}</td>
              </tr>
              <tr v-if="history.length === 0">
                <td colspan="6" class="text-center text-muted py-5">
                  <i class="bi bi-folder-x display-4"></i>
                  <p class="mt-2">No medical history records found.</p>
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
  name: 'PatientHistory',
  data() {
    return {
      history: []
    };
  },
  methods: {
    // 1. Fetch History
    async fetchHistory() {
      try {
        // Backend extracts patient ID from Token automatically
        const res = await axios.get('http://127.0.0.1:5000/api/patient/history', {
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
      const headers = ['Date', 'Time', 'Doctor', 'Status', 'Diagnosis', 'Prescription', 'Notes'];
      
      // Map Data
      const rows = this.history.map(row => [
        row.date,
        row.time,
        `"${row.doctor}"`,
        row.status,
        `"${row.diagnosis || ''}"`,
        `"${row.prescription || ''}"`,
        `"${row.notes || ''}"`
      ]);

      // Create CSV String
      const csvContent = [
        headers.join(','), 
        ...rows.map(r => r.join(','))
      ].join('\n');

      // Trigger Download
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'my_medical_history.csv');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },

    // Helper
    getStatusBadge(status) {
      return {
        'booked': 'badge bg-secondary',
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