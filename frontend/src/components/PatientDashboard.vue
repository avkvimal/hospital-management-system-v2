<template>
  <div class="container-fluid py-4">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="text-primary">
        <i class="bi bi-person-heart"></i> Welcome <span class="fw-bold">{{ $store.state.name || 'Patient' }}</span>
      </h2>
      <div class="d-flex gap-2">
        <button class="btn btn-outline-secondary" data-bs-toggle="modal" data-bs-target="#profileModal">
          <i class="bi bi-pencil-square"></i> Edit Profile
        </button>
        <button class="btn btn-outline-primary" data-bs-toggle="modal" data-bs-target="#historyModal">
          <i class="bi bi-journal-medical"></i> Medical History
        </button>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow-sm">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Upcoming Appointments</h5>
          </div>
          <div class="card-body">
            <div v-if="appointments.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-calendar-x display-4"></i>
              <p class="mt-2">No upcoming appointments.</p>
            </div>
            <div v-else class="list-group list-group-flush">
              <div v-for="appt in appointments" :key="appt.id" class="list-group-item d-flex justify-content-between align-items-center">
                <div>
                  <h6 class="mb-0 text-primary">{{ appt.doctor_name }}</h6>
                  <small class="text-muted">{{ appt.department }}</small>
                  <div class="mt-1">
                    <span class="badge bg-light text-dark border me-2">
                      <i class="bi bi-calendar-event"></i> {{ appt.date }}
                    </span>
                    <span class="badge bg-light text-dark border">
                      <i class="bi bi-clock"></i> {{ appt.time }}
                    </span>
                  </div>
                </div>
                <div class="text-end">
                  <span class="badge mb-2 d-block" :class="getStatusBadge(appt.status)">
                    {{ capitalize(appt.status) }}
                  </span>
                  <button v-if="appt.status === 'booked'" class="btn btn-sm btn-outline-danger" @click="cancelAppointment(appt.id)">
                    <i class="bi bi-x-circle"></i> Cancel
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-lg-4 mb-3">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Departments</h5>
          </div>
          <div class="card-body">
            <ul class="list-group list-group-flush">
              <li v-for="dept in departments" :key="dept.id" class="list-group-item d-flex justify-content-between align-items-center">
                <span>{{ dept.name }}</span>
                <button class="btn btn-sm btn-outline-primary" @click="searchDoctorsByDept(dept.id)">
                  <i class="bi bi-search"></i> View Doctors
                </button>
              </li>
            </ul>
          </div>
        </div>
      </div>
      <div class="col-lg-8 mb-3">
        <div class="card shadow-sm h-100">
          <div class="card-header bg-white d-flex justify-content-between align-items-center">
            <h5 class="mb-0 text-primary">Search Doctors</h5>
            <div class="input-group input-group-sm">
              <input v-model="searchQuery" type="text" class="form-control" placeholder="Search by name or specialization...">
              <button class="btn btn-outline-secondary" @click="searchDoctors">
                <i class="bi bi-search"></i>
              </button>
            </div>
          </div>
          <div class="card-body">
            <div v-if="doctors.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-person-lines-fill display-4"></i>
              <p class="mt-2">No doctors found. Try searching!</p>
            </div>
            <div v-else class="row">
              <div v-for="doctor in doctors" :key="doctor.id" class="col-md-6 mb-3">
                <div class="card h-100">
                  <div class="card-body">
                    <h6 class="card-title text-primary">{{ doctor.name }}</h6>
                    <p class="card-text">{{ doctor.specialization }}</p>
                    <p class="text-muted small">Fee: ₹{{ doctor.consultation_fee }} | Slots: {{ doctor.total_available_slots }}</p>
                    <div class="d-flex gap-2">
                        <button class="btn btn-sm btn-outline-info" @click="showDoctorDetails(doctor)">
                          <i class="bi bi-info-circle"></i> Details
                        </button>
                        <button class="btn btn-sm btn-success" @click="openBookingModal(doctor)">
                          <i class="bi bi-calendar-check"></i> Check Availability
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

    <DoctorAvailabilityModal 
      ref="bookingModal"
      :is-patient="true"
      :doctor-id="selectedDoctor.id"
      :doctor-name="selectedDoctor.name"
      @book="submitBooking"
    />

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

    <div class="modal fade" id="historyModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Medical History</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <div v-if="history.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-journal-x display-4"></i>
              <p>No history available yet.</p>
            </div>
            <div v-else class="table-responsive">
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
              <button class="btn btn-outline-secondary" @click="exportHistory">
                <i class="bi bi-download"></i> Export as CSV
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="modal fade" id="doctorDetailsModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header border-0">
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body text-center py-4">
            <div class="mb-3">
              <i class="bi bi-person-circle" style="font-size: 80px; color: #6c757d;"></i>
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