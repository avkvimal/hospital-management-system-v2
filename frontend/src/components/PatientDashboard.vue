<template>
  <div class="container-fluid py-4">
    <!-- Header -->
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
        <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#bookingModal">
          <i class="bi bi-calendar-plus"></i> Book Appointment
        </button>
      </div>
    </div>

    <!-- Upcoming Appointments Card -->
    <div class="row mb-4">
      <div class="col-12">
        <div class="card shadow-sm">
          <div class="card-header bg-white">
            <h5 class="mb-0 text-primary">Upcoming Appointments</h5>
          </div>
          <div class="card-body">
            <div v-if="appointments.length === 0" class="text-center py-5 text-muted">
              <i class="bi bi-calendar-x display-4"></i>
              <p class="mt-2">No upcoming appointments. <a href="#" @click.prevent="openBookingModal">Book one now!</a></p>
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

    <!-- Departments & Book Section -->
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
                    <button class="btn btn-sm btn-success" @click="selectDoctor(doctor.id)">
                      <i class="bi bi-calendar-check"></i> View Availability & Book
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Modals -->
    <!-- Booking Modal -->
    <div class="modal fade" id="bookingModal" tabindex="-1">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Book Appointment</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitBooking">
              <div class="mb-3">
                <label class="form-label">Doctor</label>
                <input v-model="selectedDoctor.name" class="form-control" readonly>
              </div>
              <div class="row mb-3">
                <div class="col-md-6">
                  <label class="form-label">Date</label>
                  <select v-model="bookingForm.date" class="form-select" required @change="fetchAvailability">
                    <option value="">Select Date</option>
                    <option v-for="(day, date) in availabilityData" :key="date" :value="date">
                      {{ day.day_name }} ({{ date }})
                    </option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label">Time</label>
                  <select v-model="bookingForm.time" class="form-select" required>
                    <option value="">Select Time</option>
                    <option v-for="slot in availableSlots" :key="slot" :value="slot">
                      {{ slot }}
                    </option>
                  </select>
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label">Reason</label>
                <textarea v-model="bookingForm.reason" class="form-control" rows="3" placeholder="Brief description of your concern..."></textarea>
              </div>
              <button type="submit" class="btn btn-success" :disabled="!bookingForm.date || !bookingForm.time">
                Book Appointment
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>

    <!-- Profile Edit Modal -->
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
  </div>
</template>

<script>
import axios from 'axios';
import { Modal } from 'bootstrap';

export default {
  name: 'PatientDashboard',
  data() {
    return {
      departments: [],
      appointments: [],
      doctors: [],
      history: [],
      searchQuery: '',
      selectedDoctor: { id: null, name: '' },
      availabilityData: {},
      availableSlots: [],
      bookingForm: { date: '', time: '', reason: '' },
      profileForm: {
        name: '',
        email: '',
        mobile: '',
        address: '',
        pin_code: '',
        blood_group: '',
        emergency_contact: ''
      }
    };
  },
  methods: {
    // 1. Fetch Dashboard Data
    async fetchDashboard() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/patient/dashboard', {
          headers: { Authorization: this.$store.state.token }
        });
        this.departments = res.data.departments;
        this.appointments = res.data.appointments;
      } catch (err) {
        console.error('Dashboard fetch error:', err);
        alert('Failed to load dashboard');
      }
    },

    // 2. Search Doctors
    async searchDoctors() {
      try {
        const params = { q: this.searchQuery };
        if (this.selectedDeptId) params.department_id = this.selectedDeptId;
        const res = await axios.get('http://127.0.0.1:5000/api/patient/doctors/search', {
          params,
          headers: { Authorization: this.$store.state.token }
        });
        this.doctors = res.data;
      } catch (err) {
        console.error('Search error:', err);
        alert('Search failed');
      }
    },

    // 3. Search by Department
    searchDoctorsByDept(deptId) {
      this.selectedDeptId = deptId;
      this.searchQuery = '';
      this.doctors = []; // Clear previous
      this.searchDoctors(); // Trigger search
    },

    // 4. Select Doctor & Fetch Availability
    async selectDoctor(doctorId) {
      this.selectedDoctor.id = doctorId;
      try {
        const res = await axios.get(`http://127.0.0.1:5000/api/patient/doctor/${doctorId}/availability`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.selectedDoctor.name = res.data.doctor_name;
        this.availabilityData = res.data.availability;
        this.bookingForm.date = ''; // Reset form
        this.availableSlots = [];
        // Show booking modal
        const modal = new Modal(document.getElementById('bookingModal'));
        modal.show();
      } catch (err) {
        console.error('Availability fetch error:', err);
        alert('Failed to load availability');
      }
    },

    // 5. Fetch Slots for Selected Date
    fetchAvailability() {
      if (this.bookingForm.date) {
        this.availableSlots = this.availabilityData[this.bookingForm.date]?.slots || [];
        this.bookingForm.time = ''; // Reset time
      }
    },

    // 6. Submit Booking
    async submitBooking() {
      if (!this.bookingForm.date || !this.bookingForm.time) return;
      
      // === FIX START: Extract Start Time from Range ===
      // The value is "16:00 - 21:00", we need just "16:00"
      let timePart = this.bookingForm.time;
      if (timePart.includes('-')) {
         // Split by space or hyphen and take the first part
         timePart = timePart.split('-')[0].trim(); 
      }
      // === FIX END ===

      const isoDateTime = `${this.bookingForm.date}T${timePart}:00`;
      
      try {
        await axios.post('http://127.0.0.1:5000/api/patient/appointment', {
          doctor_id: this.selectedDoctor.id,
          appointment_datetime: isoDateTime,
          reason: this.bookingForm.reason
        }, {
          headers: { Authorization: this.$store.state.token }
        });
        
        alert('Appointment booked successfully!');
        this.fetchDashboard(); // Refresh UI
        
        // Hide modal
        const modal = Modal.getInstance(document.getElementById('bookingModal'));
        modal.hide();
        this.resetBookingForm();
        
      } catch (err) {
        console.error(err);
        alert(err.response?.data?.msg || 'Booking failed');
      }
    },

    // 7. Cancel Appointment
    async cancelAppointment(id) {
      if (!confirm('Are you sure you want to cancel?')) return;
      try {
        await axios.put(`http://127.0.0.1:5000/api/patient/appointment/${id}/cancel`, {}, {
          headers: { Authorization: this.$store.state.token }
        });
        this.fetchDashboard();
        alert('Appointment cancelled');
      } catch (err) {
        alert('Cancellation failed');
      }
    },

    // 8. Fetch & Show History
    async fetchHistory() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/patient/history', {
          headers: { Authorization: this.$store.state.token }
        });
        this.history = res.data;
      } catch (err) {
        console.error('History error:', err);
        alert('Failed to load history');
      }
    },

    // 9. Export History (Async Job Trigger)
    async exportHistory() {
      try {
        // Assume endpoint triggers Celery job and returns task ID
        const res = await axios.post('http://127.0.0.1:5000/api/patient/history/export', {}, {
          headers: { Authorization: this.$store.state.token }
        });
        alert(`Export started! Task ID: ${res.data.task_id}. You'll receive an email when ready.`);
      } catch (err) {
        alert('Export failed');
      }
    },

    // 10. Update Profile
    async updateProfile() {
      try {
        await axios.put('http://127.0.0.1:5000/api/patient/profile', this.profileForm, {
          headers: { Authorization: this.$store.state.token }
        });
        alert('Profile updated!');
        this.$store.commit('auth_success', { ...this.$store.state, name: this.profileForm.name }); // Update store
        // Hide modal
        const modal = Modal.getInstance(document.getElementById('profileModal'));
        modal.hide();
      } catch (err) {
        alert('Update failed');
      }
    },

    // Helpers
    getStatusBadge(status) {
      return {
        'booked': 'bg-primary',
        'completed': 'bg-success',
        'cancelled': 'bg-danger',
        'in_progress': 'bg-warning text-dark'
      }[status] || 'bg-secondary';
    },
    capitalize(str) {
      return str.charAt(0).toUpperCase() + str.slice(1);
    },
    resetBookingForm() {
      this.bookingForm = { date: '', time: '', reason: '' };
      this.selectedDoctor = { id: null, name: '' };
      this.availabilityData = {};
      this.availableSlots = [];
    },
    openBookingModal() {
      // Fallback: Open with first doctor or prompt search
      if (this.doctors.length === 0) {
        this.searchDoctors(); // Ensure list loaded
      }
      if (this.doctors.length > 0) {
        this.selectDoctor(this.doctors[0].id);
      }
    }
  },
  mounted() {
    this.fetchDashboard();
    // Load initial profile for edit modal
    this.profileForm = {
      name: this.$store.state.name,
      email: this.$store.state.username, // Assuming username is email
      mobile: '', // Fetch if needed
      address: '',
      pin_code: '',
      blood_group: '',
      emergency_contact: ''
    };
    // Listen for history modal open
    document.getElementById('historyModal').addEventListener('shown.bs.modal', () => {
      if (this.history.length === 0) this.fetchHistory();
    });
  }
};
</script>

<style scoped>
.card { transition: box-shadow 0.3s; }
.card:hover { box-shadow: 0 0.5rem 1rem rgba(0,0,0,0.15); }
.badge { font-size: 0.75rem; }
</style>