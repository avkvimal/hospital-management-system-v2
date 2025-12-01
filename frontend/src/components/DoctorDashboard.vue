<template>
  <div class="container-fluid py-4 bg-light min-vh-100">

    <!-- Header Section (keep as is) -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card border-0 shadow-sm bg-gradient bg-success text-white">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center flex-wrap gap-3">
              <div>
                <h2 class="mb-1 fw-bold">
                  <i class="bi bi-person-circle me-2"></i>Welcome, {{ $store.state.name || 'Doctor' }}!
                </h2>
                <p class="mb-0 opacity-75">Manage your appointments and patient care</p>
              </div>
              <div class="d-flex gap-2 flex-wrap">
                <button class="btn btn-light btn-lg shadow-sm" @click="openAvailabilityModal">
                  <i class="bi bi-calendar-check me-2"></i>Set Availability
                </button>
                <button class="btn btn-outline-light btn-lg" @click="openMyHistory">
                  <i class="bi bi-journal-medical me-2"></i>My History
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Upcoming Appointments -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card border-0 shadow-sm">
          <div class="card-header bg-white border-bottom py-3">
            <div class="d-flex justify-content-between align-items-center">
              <h5 class="mb-0 fw-bold text-success">
                <i class="bi bi-calendar-event me-2"></i>Upcoming Appointments
              </h5>
              <span class="badge bg-success rounded-pill fs-6">{{ upcomingAppointments.length }}</span>
            </div>
          </div>
          <div class="card-body p-0">
            <!-- Empty State -->
            <div v-if="upcomingAppointments.length === 0" class="text-center py-5">
              <i class="bi bi-calendar-x display-1 text-muted opacity-25"></i>
              <p class="mt-3 fs-5 text-muted">No upcoming appointments scheduled.</p>
            </div>
            
            <!-- Appointments Table -->
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th class="border-0 py-3 ps-4">Sr No.</th>
                    <th class="border-0 py-3">Patient Name</th>
                    <th class="border-0 py-3">Patient History</th>
                    <th class="border-0 py-3">Date & Time</th>
                    <th class="border-0 py-3">Status</th>
                    <th class="border-0 py-3 pe-4">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(appt, index) in upcomingAppointments" :key="appt.id" class="border-bottom">
                    <td class="ps-4">{{ index + 1 }}</td>
                    <td>
                      <div class="d-flex align-items-center">
                        <div class="bg-primary bg-opacity-10 rounded-circle p-2 me-3">
                          <i class="bi bi-person-fill text-primary fs-5"></i>
                        </div>
                        <div>
                          <div class="fw-semibold">{{ appt.patient_name }}</div>
                          <small class="text-muted">{{ appt.patient_email }}</small>
                        </div>
                      </div>
                    </td>
                    <td>
                      <div class="btn-group btn-group-sm" role="group">
                        <button 
                          class="btn btn-sm btn-outline-info"
                          @click="openHistory(appt.patient_id, appt.patient_name)"
                          title="View History"
                        >
                          <i class="bi bi-file-medical me-1"></i>View
                        </button>
                        <button 
                          class="btn btn-sm btn-outline-primary"
                          @click="openUpdateHistoryForm(appt)"
                          title="Update History"
                        >
                          <i class="bi bi-pencil-square me-1"></i>Update
                        </button>
                      </div>
                    </td>
                    <td>
                      <div class="fw-semibold text-dark">{{ formatDate(appt.date) }}</div>
                      <small class="text-muted">
                        <i class="bi bi-clock me-1"></i>{{ appt.time }}
                      </small>
                    </td>
                    <td>
                      <span class="badge fs-6 fw-semibold" :class="getStatusBadge(appt.status)">
                        {{ appt.status.replace('_', ' ').toUpperCase() }}
                      </span>
                    </td>
                    <td class="pe-4">
                      <div class="btn-group btn-group-sm" role="group">
                    
                        <button 
                          v-if="appt.status === 'in_progress' || appt.status === 'booked'" 
                          class="btn btn-success"
                          @click="handleMarkComplete(appt)"
                          title="Mark as Complete"
                        >
                          <i class="bi bi-check-circle me-1"></i>Mark as complete
                        </button>
                        
                        <button 
                          v-if="appt.status !== 'completed' && appt.status !== 'cancelled'" 
                          class="btn btn-outline-danger"
                          @click="cancelAppointment(appt.id)"
                          title="Cancel Appointment"
                        >
                          <i class="bi bi-x-circle me-1"></i>Cancel
                        </button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Rest of your dashboard (Patients & Stats) - keep as is -->
    <div class="row g-4 mb-4">
      <!-- Assigned Patients -->
      <div class="col-lg-7">
        <div class="card border-0 shadow-sm h-100">
          <div class="card-header bg-white border-bottom py-3">
            <div class="d-flex justify-content-between align-items-center">
              <h5 class="mb-0 fw-bold text-success">
                <i class="bi bi-people-fill me-2"></i>My Patients
              </h5>
              <span class="badge bg-success bg-opacity-10 text-success rounded-pill fs-6">
                {{ assignedPatients.length }} Total
              </span>
            </div>
          </div>
          <div class="card-body p-0">
            <div style="max-height: 400px; overflow-y: auto;">
              <div v-if="assignedPatients.length === 0" class="text-center py-5">
                <i class="bi bi-people display-1 text-muted opacity-25"></i>
                <p class="text-muted mt-3 mb-0">No patients assigned yet.</p>
              </div>

              <div v-else class="list-group list-group-flush">
                <div 
                  v-for="p in assignedPatients" 
                  :key="p.id" 
                  class="list-group-item list-group-item-action border-0 border-bottom"
                >
                  <div class="row align-items-center g-3 py-2">
                    <div class="col-auto">
                      <div class="bg-success bg-opacity-10 rounded-circle p-3">
                        <i class="bi bi-person-fill text-success fs-4"></i>
                      </div>
                    </div>
                    <div class="col">
                      <h6 class="mb-1 fw-bold text-dark">{{ p.name}}</h6>
                      <div class="d-flex flex-wrap gap-3 mt-1">
                        <small class="text-muted">
                          <i class="bi bi-envelope-fill me-1 text-primary"></i>{{ p.email }}
                        </small>
                        <small class="text-muted">
                          <i class="bi bi-phone-fill me-1 text-success"></i>{{ p.mobile }}
                        </small>
                      </div>
                    </div>
                    <div class="col-auto">
                      <button 
                        @click="openHistory(p.id, p.name)" 
                        class="btn btn-outline-info"
                      >
                        <i class="bi bi-file-medical-fill me-2"></i>View History
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Stats (keep as is) -->
      <div class="col-lg-5">
        <div class="card border-0 shadow-sm h-100">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="mb-0 fw-bold text-primary">
              <i class="bi bi-graph-up me-2"></i>Quick Stats
            </h5>
          </div>
          <div class="card-body">
            <div class="row g-4 text-center">
              <div class="col-6">
                <div class="card border-0 bg-primary bg-opacity-10 h-100">
                  <div class="card-body py-4">
                    <i class="bi bi-calendar-check-fill text-primary fs-1 mb-3 d-block"></i>
                    <h2 class="text-primary fw-bold mb-2">{{ totalAppointments }}</h2>
                    <p class="text-muted mb-0 fw-semibold">Total Appointments</p>
                  </div>
                </div>
              </div>
              <div class="col-6">
                <div class="card border-0 bg-success bg-opacity-10 h-100">
                  <div class="card-body py-4">
                    <i class="bi bi-check-circle-fill text-success fs-1 mb-3 d-block"></i>
                    <h2 class="text-success fw-bold mb-2">{{ completedToday }}</h2>
                    <p class="text-muted mb-0 fw-semibold">Completed Today</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <DoctorAvailabilityModal ref="availabilityModal" @availability-updated="fetchDashboard" />
    
    <!-- Treatment Modal (keep as is) -->
    <div class="modal fade" id="treatmentModal" tabindex="-1" ref="treatmentModalRef">
      <div class="modal-dialog modal-lg modal-dialog-centered">
        <div class="modal-content border-0 shadow-lg">
          <div class="modal-header bg-success text-white border-0">
            <div>
              <h5 class="modal-title fw-bold mb-1">
                <i class="bi bi-clipboard-pulse me-2"></i>Complete Treatment
              </h5>
              <p class="mb-0 small opacity-75">Add diagnosis and prescription</p>
            </div>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body p-4">
            <form @submit.prevent="saveTreatment">
              <div class="mb-4">
                <label class="form-label fw-bold">
                  <i class="bi bi-heart-pulse me-2 text-danger"></i>Diagnosis *
                </label>
                <input 
                  v-model="treatmentForm.diagnosis" 
                  type="text" 
                  class="form-control form-control-lg" 
                  required 
                  placeholder="e.g., Viral Fever, Hypertension"
                >
              </div>
              
              <div class="mb-4">
                <label class="form-label fw-bold">
                  <i class="bi bi-capsule me-2 text-primary"></i>Prescription *
                </label>
                <textarea 
                  v-model="treatmentForm.prescription" 
                  class="form-control form-control-lg" 
                  rows="4" 
                  required 
                  placeholder="e.g., Paracetamol 500mg - 1 tablet twice daily after meals"
                ></textarea>
              </div>
              
              <div class="mb-3">
                <label class="form-label fw-bold">
                  <i class="bi bi-journal-text me-2 text-secondary"></i>Additional Notes
                </label>
                <textarea 
                  v-model="treatmentForm.notes" 
                  class="form-control" 
                  rows="3"
                  placeholder="Follow-up recommendations, lifestyle changes, etc."
                ></textarea>
              </div>
            </form>
          </div>
          <div class="modal-footer border-0 bg-light">
            <button type="button" class="btn btn-outline-secondary px-4" data-bs-dismiss="modal">
              <i class="bi bi-x-lg me-2"></i>Cancel
            </button>
            <button type="button" class="btn btn-success px-5 shadow-sm" @click="saveTreatment">
              <i class="bi bi-check-circle me-2"></i>Complete & Save
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Patient History Modal (READ-ONLY) -->
    <div class="modal fade" id="historyModal" tabindex="-1">
      <div class="modal-dialog modal-xl modal-dialog-scrollable modal-dialog-centered">
        <div class="modal-content border-0">
          <div class="modal-header border-bottom-0 pb-0">
            <h3 class="modal-title">Patient History</h3>
            <button
              type="button"
              class="btn btn-outline-primary px-4 rounded-pill"
              data-bs-dismiss="modal"
            >
              Back
            </button>
          </div>
          <div class="modal-body pt-2">
            <PatientHistory
              v-if="selectedPatientId"
              role="doctor"
              :patientId="selectedPatientId"
              :showBack="false"
            />
          </div>
        </div>
      </div>
    </div>
    <!-- Update Patient History Form Modal -->
    <UpdatePatientHistoryForm 
      ref="updateHistoryForm" 
      @history-updated="handleHistoryUpdated"
    />
    <!-- Doctor History Modal -->
    <DoctorHistory ref="doctorHistory" />
  </div>
</template>

<script>
import { Modal } from 'bootstrap';
import DoctorAvailabilityModal from './DoctorAvailabilityModal.vue';
import PatientHistory from './PatientHistory.vue';
import UpdatePatientHistoryForm from './UpdatePatientHistoryForm.vue';
import DoctorHistory from './DoctorHistory.vue';

export default {
  name: 'DoctorDashboard',
  components: {
    DoctorAvailabilityModal,
    PatientHistory,
    UpdatePatientHistoryForm,
    DoctorHistory
  },
  data() {
    return {
      upcomingAppointments: [],
      assignedPatients: [],
      currentDoctorName: '',
      totalAppointments: 0,
      completedToday: 0,
      currentAppointmentId: null,
      treatmentForm: { diagnosis: '', prescription: '', notes: '' },
      treatmentModalInstance: null,
      selectedPatientId: null,
      historyModalInstance: null,
    };
  },
  async mounted() {
    this.treatmentModalInstance = new Modal(this.$refs.treatmentModalRef);
    this.historyModalInstance = new Modal(document.getElementById('historyModal'));
    //this.myHistoryModalInstance = new Modal(this.$refs.myHistoryModalRef);
    await this.fetchDashboard();
    this.fetchDoctorName();
  },
  methods: {
    openAvailabilityModal() {
      this.$refs.availabilityModal.open(); 
    },

    openTreatmentModal(appt) {
      this.currentAppointmentId = appt.id;
      this.treatmentForm = { diagnosis: '', prescription: '', notes: '' };
      this.treatmentModalInstance.show();
    },

    openUpdateHistoryForm(appt) {
      this.$refs.updateHistoryForm.open(appt);
    },

    handleHistoryUpdated() {
      this.fetchDashboard();
    },

    async fetchDashboard() {
      try {
        const [apptRes, patientsRes] = await Promise.all([
          this.$axios.get('/api/doctor/dashboard'),
          this.$axios.get('/api/doctor/patients')
        ]);

        this.upcomingAppointments = apptRes.data;
        this.assignedPatients = patientsRes.data;
        
        this.totalAppointments = this.upcomingAppointments.length;
        const todayStr = new Date().toISOString().split('T')[0];
        this.completedToday = this.upcomingAppointments.filter(
          a => a.status === 'completed' && a.date.includes(todayStr)
        ).length;
      } catch (err) {
        console.error('Dashboard Load Error:', err);
      }
    },

    async fetchDoctorName() {
      this.currentDoctorName = this.$store.state.user?.name || 'Doctor';
    },

    async startAppointment(id) {
      try {
        await this.$axios.put(`/api/doctor/appointment/${id}/status`, { status: 'in_progress' });
        this.fetchDashboard();
      } catch (err) {
        alert('Error starting appointment');
      }
    },

    async cancelAppointment(id) {
      if (!confirm('Are you sure you want to cancel this appointment?')) return;
      try {
        await this.$axios.put(`/api/doctor/appointment/${id}/status`, { status: 'cancelled' });
        this.fetchDashboard();
      } catch (err) {
        alert('Error cancelling appointment');
      }
    },

    async handleMarkComplete(appt) {
      try {
        // 1. Check if there is at least one Treatment for this appointment
        const res = await this.$axios.get(`/api/doctor/patient/${appt.patient_id}/history`);
        const history = res.data || [];

        const hasThisAppt = history.some(h => h.appointment_id === appt.id);

        if (!hasThisAppt) {
          alert('Please update patient history first using the "Update" button before marking as complete.');
          return;
        }

        // 2. Only mark appointment as completed
        await this.$axios.put(`/api/doctor/appointment/${appt.id}/status`, { status: 'completed' });

        this.fetchDashboard();
        alert('Appointment marked as completed.');

      } catch (err) {
        console.error('Error in mark complete:', err);
        alert('Failed to mark appointment as complete.');
      }
    },

    async saveTreatment() {
      if (!this.treatmentForm.diagnosis || !this.treatmentForm.prescription) {
        alert('Diagnosis and Prescription are required.');
        return;
      }

      try {
        await this.$axios.post(`/api/doctor/appointment/${this.currentAppointmentId}/treatment`, {
          diagnosis: this.treatmentForm.diagnosis,
          prescription: this.treatmentForm.prescription,
          notes: this.treatmentForm.notes
        });

        await this.$axios.put(`/api/doctor/appointment/${this.currentAppointmentId}/status`, 
          { status: 'completed' }
        );

        this.treatmentModalInstance.hide();
        this.fetchDashboard();
        alert('Treatment saved and appointment completed!');
      } catch (err) {
        console.error(err);
        alert('Failed to save treatment.');
      }
    },

    openHistory(patientId, patientName) {
      this.selectedPatientId = patientId;
      this.selectedPatientName = patientName || 'Patient';
      if (!this.historyModalInstance) {
        this.historyModalInstance = new Modal(document.getElementById('historyModal'));
      }
      this.historyModalInstance.show();
    },

    openMyHistory() {
      this.$refs.doctorHistory.open();
    },

    formatDate(dateStr) {
      if (!dateStr) return '';
      const date = new Date(dateStr);
      return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' });
    },
    
    getStatusBadge(status) {
      const map = {
        booked: 'bg-primary',
        in_progress: 'bg-warning text-dark',
        completed: 'bg-success',
        cancelled: 'bg-danger'
      };
      return map[status] || 'bg-secondary';
    }
  }
};
</script>

<style scoped>
/* Minimal CSS - Bootstrap only */
</style>
