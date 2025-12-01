<template>
  <div class="container-fluid py-4 bg-light min-vh-100">

    <!-- Header Section -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card border-0 shadow-sm bg-gradient bg-primary text-white">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center flex-wrap gap-3">
              <div>
                <h2 class="mb-1 fw-bold">
                  <i class="bi bi-person-heart me-2"></i>Welcome, {{ $store.state.name || 'Patient' }}!
                </h2>
                <p class="mb-0 opacity-75">Manage your appointments and medical records</p>
              </div>
              <div class="d-flex gap-2 flex-wrap">
                <button class="btn btn-light btn-lg shadow-sm" data-bs-toggle="modal" data-bs-target="#profileModal">
                  <i class="bi bi-pencil-square me-2"></i>Edit Profile
                </button>
                <button class="btn btn-outline-light btn-lg" data-bs-toggle="modal" data-bs-target="#historyModal">
                  <i class="bi bi-journal-medical me-2"></i>Medical History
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
              <h5 class="mb-0 fw-bold text-primary">
                <i class="bi bi-calendar-event me-2"></i>Upcoming Appointments
              </h5>
              <span class="badge bg-primary rounded-pill fs-6">{{ appointments.length }}</span>
            </div>
          </div>
          <div class="card-body p-0">
            <!-- Empty State -->
            <div v-if="appointments.length === 0" class="text-center py-5">
              <i class="bi bi-calendar-x display-1 text-muted opacity-25"></i>
              <p class="mt-3 fs-5 text-muted">No upcoming appointments scheduled.</p>
            </div>
            
            <!-- Appointments List -->
            <div v-else class="list-group list-group-flush">
              <div v-for="appt in appointments" :key="appt.id" class="list-group-item list-group-item-action border-bottom">
                <div class="row align-items-center g-3 py-3">
                  <div class="col-auto">
                    <div class="bg-primary bg-opacity-10 rounded-circle p-3">
                      <i class="bi bi-person-fill text-primary fs-4"></i>
                    </div>
                  </div>
                  <div class="col">
                    <h6 class="mb-1 fw-bold text-dark">{{ appt.doctor_name }}</h6>
                    <small class="text-muted">{{ appt.department }}</small>
                    <div class="mt-2">
                      <span class="badge bg-light text-dark border rounded-pill me-2">
                        <i class="bi bi-calendar-event me-1"></i>{{ appt.date }}
                      </span>
                      <span class="badge bg-light text-dark border rounded-pill">
                        <i class="bi bi-clock me-1"></i>{{ appt.time }}
                      </span>
                    </div>
                  </div>
                  <div class="col-auto">
                    <div class="d-flex flex-column gap-2">
                      <span class="badge fs-6 fw-semibold" :class="getStatusBadge(appt.status)">
                        {{ capitalize(appt.status) }}
                      </span>
                      <button v-if="appt.status === 'booked'" 
                              class="btn btn-sm btn-outline-danger" 
                              @click="cancelAppointment(appt.id)"
                              title="Cancel Appointment">
                        <i class="bi bi-x-circle me-1"></i>Cancel
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Departments & Doctor Search -->
    <div class="row g-4 mb-4">
      <!-- Departments -->
      <div class="col-lg-4">
        <div class="card border-0 shadow-sm h-100">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="mb-0 fw-bold text-primary">
              <i class="bi bi-building-gear me-2"></i>Departments
            </h5>
          </div>
          <div class="card-body p-0">
            <div style="max-height: 400px; overflow-y: auto;">
              <ul class="list-group list-group-flush">
                <li v-for="dept in departments" :key="dept.id" class="list-group-item border-0 border-bottom px-3 py-3">
                  <div class="d-flex justify-content-between align-items-center">
                    <span class="fw-semibold">{{ dept.name }}</span>
                    <button class="btn btn-sm btn-outline-primary" @click="searchDoctorsByDept(dept.id)">
                      <i class="bi bi-search me-1"></i>View Doctors
                    </button>
                  </div>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- Doctor Search -->
      <div class="col-lg-8">
        <div class="card border-0 shadow-sm h-100">
          <div class="card-header bg-white border-bottom py-3">
            <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
              <h5 class="mb-0 fw-bold text-primary">
                <i class="bi bi-search-heart me-2"></i>Find Doctors
              </h5>
              <div class="input-group input-group-sm" style="max-width: 300px;">
                <input v-model="searchQuery" type="text" class="form-control" placeholder="Search by name or specialization...">
                <button class="btn btn-outline-secondary" @click="searchDoctors">
                  <i class="bi bi-search"></i>
                </button>
              </div>
            </div>
          </div>
          <div class="card-body p-0">
            <!-- Empty State -->
            <div v-if="doctors.length === 0" class="text-center py-5">
              <i class="bi bi-person-lines-fill display-1 text-muted opacity-25"></i>
              <p class="mt-3 fs-5 text-muted">No doctors found. Try searching!</p>
            </div>
            
            <!-- Doctors Grid -->
            <div v-else class="row g-3 p-4">
              <div v-for="doctor in doctors" :key="doctor.id" class="col-md-6 col-lg-4">
                <div class="card border-0 shadow-sm h-100">
                  <div class="card-body py-4">
                    <div class="text-center mb-3">
                      <div class="text-center mb-3"><i class="bi bi-person-circle" style="font-size: 80px; color: rgb(18, 113, 253);"></i></div>

                    </div>
                    <h6 class="card-title fw-bold text-primary mb-2 text-center">{{ doctor.name }}</h6>
                    <p class="text-muted text-center mb-3">{{ doctor.specialization }}</p>
                    <div class="text-center mb-3">
                      <small class="text-success fw-semibold">
                        <i class="bi bi-currency-rupee me-1"></i>{{ doctor.consultation_fee }}
                      </small>
                      <br>
                      <small class="text-muted">{{ doctor.total_available_slots }} slots available</small>
                    </div>
                    <div class="d-grid gap-2">
                      <button class="btn btn-outline-info btn-sm" @click="showDoctorDetails(doctor)">
                        <i class="bi bi-info-circle me-2"></i>View Details
                      </button>
                      <button class="btn btn-primary btn-sm" @click="openBookingModal(doctor)">
                        <i class="bi bi-calendar-check me-2"></i>Check Availability
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Doctor Model --> 
    <DoctorAvailabilityModal 
      ref="bookingModal"
      :is-patient="true"
      :doctor-id="selectedDoctor.id"
      :doctor-name="selectedDoctor.name"
      @book="submitBooking"
    />

    <!-- Profile Modal -->
    <div class="modal fade" id="profileModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Edit Profile</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="updateProfile">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input v-model="profileForm.name" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="profileForm.email" type="email" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Mobile</label>
                <input v-model="profileForm.mobile" type="tel" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Address</label>
                <textarea v-model="profileForm.address" class="form-control" rows="2"></textarea>
              </div>
              <div class="mb-3">
                <label class="form-label">Pin Code</label>
                <input v-model="profileForm.pin_code" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Blood Group</label>
                <select v-model="profileForm.blood_group" class="form-select">
                  <option value="">Select Blood Group</option>
                  <option value="A+">A+</option>
                  <option value="A-">A-</option>
                  <option value="B+">B+</option>
                  <option value="B-">B-</option>
                  <option value="AB+">AB+</option>
                  <option value="AB-">AB-</option>
                  <option value="O+">O+</option>
                  <option value="O-">O-</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Emergency Contact</label>
                <input v-model="profileForm.emergency_contact" type="tel" class="form-control">
              </div>
              <button type="submit" class="btn btn-primary">Update Profile</button>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- History Modal -->
    <div class="modal fade" id="historyModal" tabindex="-1">
      <div class="modal-dialog modal-xl modal-dialog-scrollable modal-dialog-centered">
        <div class="modal-content border-0">
          <div class="modal-header border-bottom-0 pb-0">
            <h3 class="modal-title fw-bold">
              <i class="bi bi-journal-medical me-2 text-primary"></i>Medical History
            </h3>
            <button type="button" class="btn btn-outline-primary px-4 rounded-pill" data-bs-dismiss="modal">
              Back
            </button>
          </div>
          <div class="modal-body pt-2">
            <div v-if="history.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-journal-x display-1 opacity-25"></i>
              <p class="mt-3 fs-5">No history available yet.</p>
            </div>
            <div v-else class="table-responsive">
              <!-- Table remains same but inherits better styling -->
              <table class="table table-hover">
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
                  <tr v-for="item in history" :key="item.id">
                    <td>{{ item.date }} {{ item.time }}</td>
                    <td>{{ item.doctor }}</td>
                    <td><span class="badge" :class="getStatusBadge(item.status)">{{ capitalize(item.status) }}</span></td>
                    <td>{{ item.diagnosis }}</td>
                    <td>{{ item.prescription }}</td>
                    <td><small>{{ item.notes }}</small></td>
                  </tr>
                </tbody>
              </table>
              <div class="text-end mt-3">
                <button class="btn btn-outline-success" @click="exportHistory">
                  <i class="bi bi-download me-2"></i>Export as CSV
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Doctor Details Modal -->
    <div class="modal fade" id="doctorDetailsModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header border-0">
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body text-center py-4">
            <div class="mb-3">
              <i class="bi bi-person-circle" style="font-size: 80px; color: rgb(18, 113, 253);"></i>
            </div>
            <h4 class="fw-bold mb-1">{{ selectedDoctorDetails.name }}</h4>
            <p class="text-muted mb-1">MBBS, DM - {{ selectedDoctorDetails.specialization }}</p>
            <p class="mb-1"><strong>{{ selectedDoctorDetails.experience_years || 8 }} Years Experience</strong></p>
            <div class="d-flex gap-2 justify-content-center mt-4">
              <button class="btn btn-outline-primary" @click="viewAvailabilityFromDetails" data-bs-dismiss="modal">
                Check Availability
              </button>
              <button class="btn btn-outline-secondary" data-bs-dismiss="modal">
                Go Back
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>
<script>
import { Modal } from 'bootstrap';
import DoctorAvailabilityModal from '../components/DoctorAvailabilityModal.vue';

export default {
  name: 'PatientDashboard',
  components: {
    DoctorAvailabilityModal
  },
  data() {
    return {
      departments: [],
      appointments: [],
      doctors: [],
      history: [],
      searchQuery: '',
      selectedDoctor: { id: null, name: '' },
      profileForm: {
        name: '', email: '', mobile: '', address: '', pin_code: '', blood_group: '', emergency_contact: ''
      },
      selectedDoctorDetails: {
        id: null, name: '', specialization: '', experience_years: 0, consultation_fee: 0
      }
    };
  },
  methods: {
    async fetchDashboard() {
      try {
        const res = await this.$axios.get('/api/patient/dashboard');
        this.departments = res.data.departments;
        this.appointments = res.data.appointments;
      } catch (err) {
        console.error('Dashboard fetch error:', err);
      }
    },

    async searchDoctors() {
      try {
        const params = { q: this.searchQuery };
        if (this.selectedDeptId) params.department_id = this.selectedDeptId;
        const res = await this.$axios.get('/api/patient/doctors/search', { params });
        this.doctors = res.data;
      } catch (err) {
        alert('Search failed');
      }
    },

    searchDoctorsByDept(deptId) {
      this.selectedDeptId = deptId;
      this.searchQuery = '';
      this.doctors = [];
      this.searchDoctors();
    },

    // Open the Booking Modal (Shared Component)
    openBookingModal(doctor) {
        this.selectedDoctor = { id: doctor.id, name: doctor.name };
        this.$nextTick(() => {
            this.$refs.bookingModal.open();
        });
    },

    // Handle Booking Confirmation from Modal
    async submitBooking({ date, slot, reason }) {
      try {
        const response = await this.$axios.post(
          `/api/patient/doctor/${this.selectedDoctor.id}/book`,
          {
            date: date,           // Backend expects 'date', not 'appointment_datetime'
            slot: slot,           // Backend expects 'slot', not 'original_slot'
            reason: reason
          }
        );
        
        alert(`Appointment booked successfully!\nCode: ${response.data.code}`);
        this.fetchDashboard();
        this.$refs.bookingModal.hideModal();
        
      } catch (err) {
        const errorMsg = err.response?.data?.msg || 'Booking failed';
        console.error('Booking error:', err.response?.data);
        
        if (errorMsg.includes('Slot no longer available') || errorMsg.includes('fully booked')) {
          alert('Slot Taken\n\nSomeone just booked this slot. Please select another.');
          this.$refs.bookingModal.fetchAvailability(); // Refresh availability
        } else if (errorMsg.includes('already have a booking')) {
          alert('You already have an appointment with this doctor on the selected date.');
        } else {
          alert(`Booking Failed: ${errorMsg}`);
        }
      }
    },

    async cancelAppointment(id) {
      if (!confirm('Are you sure you want to cancel?')) return;
      try {
        await this.$axios.put(`/api/patient/appointment/${id}/cancel`, {});
        this.fetchDashboard();
        alert('Appointment cancelled');
      } catch (err) {
        alert('Cancellation failed');
      }
    },

    async fetchHistory() {
      try {
        const res = await this.$axios.get('/api/patient/history');
        this.history = res.data;
      } catch (err) {
        console.error('History error:', err);
      }
    },

    exportHistory() {
      if (this.history.length === 0) return alert('No history data');
      let csv = 'Date,Time,Doctor,Status,Diagnosis,Prescription,Notes\n';
      this.history.forEach(item => {
        const escape = (str) => `"${String(str || '-').replace(/"/g, '""')}"`;
        csv += `${escape(item.date)},${escape(item.time)},${escape(item.doctor)},${escape(item.status)},${escape(item.diagnosis)},${escape(item.prescription)},${escape(item.notes)}\n`;
      });
      const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
      const link = document.createElement('a');
      link.href = URL.createObjectURL(blob);
      link.download = `medical_history.csv`;
      link.click();
    },

    async updateProfile() {
      try {
        await this.$axios.put('/api/patient/profile', this.profileForm);
        alert('Profile updated!');
        this.$store.commit('auth_success', { ...this.$store.state, name: this.profileForm.name }); 
        Modal.getInstance(document.getElementById('profileModal')).hide();
      } catch (err) {
        alert('Update failed');
      }
    },

    async fetchProfile() {
      try {
        const res = await this.$axios.get('/api/patient/profile');
        this.profileForm = res.data;
      } catch (err) { /* ignore */ }
    },

    showDoctorDetails(doctor) {
      this.selectedDoctorDetails = { ...doctor };
      new Modal(document.getElementById('doctorDetailsModal')).show();
    },

    viewAvailabilityFromDetails() {
      this.openBookingModal(this.selectedDoctorDetails);
    },

    getStatusBadge(status) {
      return { 'booked': 'bg-primary', 'completed': 'bg-success', 'cancelled': 'bg-danger' }[status] || 'bg-secondary';
    },
    capitalize(str) {
      return str.charAt(0).toUpperCase() + str.slice(1);
    }
  },

  async mounted() {
    await this.fetchDashboard();
    
    document.getElementById('profileModal')?.addEventListener('shown.bs.modal', this.fetchProfile);
    document.getElementById('historyModal')?.addEventListener('shown.bs.modal', () => {
      if (this.history.length === 0) this.fetchHistory();
    });
  }
};
</script>

<style scoped>
.card { transition: box-shadow 0.3s; }
.card:hover { box-shadow: 0 0.5rem 1rem rgba(0,0,0,0.15); }
.btn-outline-success:hover { background-color: #28a745; color: white; }
.btn-check:checked + .btn-outline-success { background-color: #28a745; border-color: #28a745; }
</style>