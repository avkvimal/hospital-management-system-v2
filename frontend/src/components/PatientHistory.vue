<template>
  <div class="container-fluid py-4">
    <div class="card shadow mb-4">
      
      <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-info text-white">
        <h5 class="m-0 fw-bold">
          <i class="bi bi-file-medical"></i> My Medical History
        </h5>
        
        <div>
          <!-- Instant Download (Client-side) -->
          <button @click="downloadCSV" class="btn btn-sm btn-light text-info fw-bold me-2" :disabled="history.length === 0">
            <i class="bi bi-download"></i> Download Now
          </button>

          <!-- Async Export with Email (Server + Celery) -->
          <button 
            @click="triggerServerExport" 
            class="btn btn-sm btn-success text-white fw-bold"
            :disabled="isExporting || history.length === 0"
          >
            <span v-if="isExporting">
              <span class="spinner-border spinner-border-sm me-2" role="status"></span>
              Exporting...
            </span>
            <span v-else>
              <i class="bi bi-envelope-check"></i> Email Me Full Report
            </span>
          </button>

          <router-link to="/patient" class="btn btn-sm btn-light text-info fw-bold ms-2">
            <i class="bi bi-arrow-left"></i> Back
          </router-link>
        </div>
      </div>

      <!-- Success Toast -->
      <div v-if="showSuccess" class="alert alert-success alert-dismissible fade show position-fixed top-0 end-0 m-4" style="z-index: 9999;" role="alert">
        <i class="bi bi-check-circle-fill"></i>
        <strong>Export Started!</strong> You will receive your full medical history via email shortly.
        <button type="button" class="btn-close" @click="showSuccess = false"></button>
      </div>

      <!-- Error Toast -->
      <div v-if="showError" class="alert alert-danger alert-dismissible fade show position-fixed top-0 end-0 m-4" style="z-index: 9999;" role="alert">
        <i class="bi bi-exclamation-circle-fill"></i>
        <strong>Export Failed!</strong> {{ errorMessage }}
        <button type="button" class="btn-close" @click="showError = false"></button>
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


export default {
  name: 'PatientHistory',
  data() {
    return {
      history: [],
      isExporting: false,
      showSuccess: false,
      showError: false,
      errorMessage: ''
    };
  },
  methods: {
    async fetchHistory() {
      try {
        const res = await this.$axios.get('/api/patient/history');
        this.history = res.data;
      } catch (err) {
        console.error("Error loading history", err);
        this.showErrorToast("Failed to load history. Please try again.");
      }
    },

    // Instant Client-Side CSV Download
    downloadCSV() {
      if (this.history.length === 0) {
        this.showErrorToast("No data to export");
        return;
      }

      const headers = ['Date', 'Time', 'Doctor', 'Status', 'Diagnosis', 'Prescription', 'Notes'];
      const rows = this.history.map(row => [
        row.date,
        row.time,
        `"${row.doctor}"`,
        row.status,
        `"${row.diagnosis || ''}"`,
        `"${row.prescription || ''}"`,
        `"${row.notes || ''}"`
      ]);

      const csvContent = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `My_Medical_History_${new Date().toISOString().slice(0,10)}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },

    // Server-Side Async Export (Celery + Email)
    async triggerServerExport() {
      this.isExporting = true;
      this.showSuccess = false;
      this.showError = false;

      try {
        console.log("Sending export request to: /api/patient/export-csv");
        
        const response = await this.$axios.post('/api/patient/export-csv', {});

        console.log("Export response:", response.data);
        this.showSuccess = true;
        setTimeout(() => this.showSuccess = false, 8000);

      } catch (err) {
        const msg = err.response?.data?.msg || err.response?.data?.error || "Export failed. Please try again.";
        console.error("Export error:", err);
        this.showErrorToast(msg);
      } finally {
        this.isExporting = false;
      }
    },


    showErrorToast(message) {
      this.errorMessage = message;
      this.showError = true;
      setTimeout(() => this.showError = false, 8000);
    },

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

<style scoped>
.spinner-border-sm {
  width: 1rem;
  height: 1rem;
}
</style>