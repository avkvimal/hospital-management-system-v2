<template>
  <div class="container-fluid py-4">
    <div class="card shadow mb-4">
      
      <div class="card-header py-3 d-flex flex-row align-items-center justify-content-between bg-info text-white">
        <h5 class="m-0 fw-bold">
          <i class="bi bi-file-medical"></i>
          {{ headerTitle }}
        </h5>
        
        <div>
          <!-- Instant Download (Client-side) -->
          <button
            @click="downloadCSV"
            class="btn btn-sm btn-light text-info fw-bold me-2"
            :disabled="history.length === 0"
          >
            <i class="bi bi-download"></i> Download Now
          </button>

          <!-- Async Export with Email (Server + Celery) -->
          <button 
            v-if="showEmailButton"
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

          <button
            v-if="showBackButton"
            class="btn btn-sm btn-light text-info fw-bold ms-2"
            @click="goBack"
          >
            <i class="bi bi-arrow-left"></i> Back
          </button>
        </div>
      </div>

      <!-- Success/Error Toasts -->
      <div
        v-if="showSuccess"
        class="alert alert-success alert-dismissible fade show position-fixed top-0 end-0 m-4"
        style="z-index: 9999;"
        role="alert"
      >
        <i class="bi bi-check-circle-fill"></i>
        <strong>Export Started!</strong> You will receive the full medical history via email shortly.
        <button type="button" class="btn-close" @click="showSuccess = false"></button>
      </div>

      <div
        v-if="showError"
        class="alert alert-danger alert-dismissible fade show position-fixed top-0 end-0 m-4"
        style="z-index: 9999;"
        role="alert"
      >
        <i class="bi bi-exclamation-circle-fill"></i>
        <strong>Error!</strong> {{ errorMessage }}
        <button type="button" class="btn-close" @click="showError = false"></button>
      </div>

      <div class="card-body">
        <div class="table-responsive">
          <table class="table table-hover align-middle">
            <thead class="table-light">
              <tr>
                <th>Visit No.</th>
                <th>Visit Type</th>
                <th>Date & Time</th>
                <th>Doctor</th>
                <th>Tests Done</th>
                <th>Diagnosis</th>
                <th>Prescription</th>
                <th>Medicines</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(appt, index) in history" :key="appt.id">
                <td class="fw-bold">{{ appt.visit_no || index + 1 }}</td>
                <td>
                  <span class="badge bg-info">
                    {{ appt.visit_type || 'In-person' }}
                  </span>
                </td>
                <td style="min-width: 120px;">
                  <div class="fw-bold">{{ appt.date }}</div>
                  <small class="text-muted">{{ appt.time }}</small>
                </td>
                <td>{{ appt.doctor }}</td>
                <td>{{ appt.tests_done || '-' }}</td>
                <td>{{ appt.diagnosis || '-' }}</td>
                <td class="small">{{ appt.prescription || '-' }}</td>
                <td class="small">{{ appt.medicines || '-' }}</td>
              </tr>
              <tr v-if="history.length === 0">
                <td colspan="8" class="text-center text-muted py-5">
                  <i class="bi bi-folder-x display-4"></i>
                  <p class="mt-2 mb-0">No medical history records found.</p>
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

  props: {
    role: {
      type: String,
      default: 'patient'
    },
    patientId: {
      type: [Number, String],
      default: null
    },
    showBack: {
      type: Boolean,
      default: false
    }
  },

  data() {
    return {
      history: [],
      isExporting: false,
      showSuccess: false,
      showError: false,
      errorMessage: ''
    };
  },

  computed: {
    headerTitle() {
      if (this.role === 'admin') return 'Patient Medical History';
      if (this.role === 'doctor') return 'Patient Medical History';
      return 'My Medical History';
    },
    showEmailButton() {
      return this.role === 'patient';
    },
    showBackButton() {
      return this.showBack;
    }
  },

  methods: {
    getHistoryEndpoint() {
      if (this.role === 'admin') {
        return `/api/admin/patient/${this.patientId}/history`;
      }
      if (this.role === 'doctor') {
        return `/api/doctor/patient/${this.patientId}/history`;
      }
      return '/api/patient/history';
    },

    async fetchHistory() {
      try {
        const url = this.getHistoryEndpoint();
        const res = await this.$axios.get(url);
        this.history = res.data;
      } catch (err) {
        console.error('Error loading history', err);
        this.showErrorToast('Failed to load history. Please try again.');
      }
    },

    goBack() {
      if (this.$router && this.role === 'patient') {
        this.$router.push('/patient');
      } else {
        this.$emit('back');
      }
    },

    downloadCSV() {
      if (this.history.length === 0) {
        this.showErrorToast('No data to export');
        return;
      }

      const headers = [
        'Visit No.', 
        'Visit Type', 
        'Date', 
        'Time', 
        'Doctor', 
        'Tests Done', 
        'Diagnosis', 
        'Prescription', 
        'Medicines'
      ];
      
      const rows = this.history.map((row, index) => [
        row.visit_no || index + 1,
        row.visit_type || 'In-person',
        row.date,
        row.time,
        `"${row.doctor}"`,
        `"${row.tests_done || ''}"`,
        `"${row.diagnosis || ''}"`,
        `"${row.prescription || ''}"`,
        `"${row.medicines || ''}"`
      ]);

      const csvContent = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
      const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `Medical_History_${new Date().toISOString().slice(0,10)}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    },

    async triggerServerExport() {
      this.isExporting = true;
      this.showSuccess = false;
      this.showError = false;

      try {
        const response = await this.$axios.post('/api/patient/export-csv', {});
        console.log('Export response:', response.data);
        this.showSuccess = true;
        setTimeout(() => (this.showSuccess = false), 8000);
      } catch (err) {
        const msg =
          err.response?.data?.msg ||
          err.response?.data?.error ||
          'Export failed. Please try again.';
        console.error('Export error:', err);
        this.showErrorToast(msg);
      } finally {
        this.isExporting = false;
      }
    },

    showErrorToast(message) {
      this.errorMessage = message;
      this.showError = true;
      setTimeout(() => (this.showError = false), 8000);
    }
  },

  mounted() {
    // initial load for cases where props are already set
    this.fetchHistory();
  },

  watch: {
    patientId: {
      immediate: true,
      handler(newVal) {
        // for doctor/admin views
        if (newVal && (this.role === 'doctor' || this.role === 'admin')) {
          this.fetchHistory();
        }
      }
    },
    role(newRole) {
      // if role changes (e.g. same component reused), refetch
      if (newRole === 'patient') {
        this.fetchHistory();
      } else if (newRole === 'doctor' || newRole === 'admin') {
        if (this.patientId) this.fetchHistory();
      }
    }
  },

};
</script>

<style scoped>
.spinner-border-sm {
  width: 1rem;
  height: 1rem;
}
</style>
