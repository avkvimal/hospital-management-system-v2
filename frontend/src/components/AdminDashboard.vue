<template>
  <div>
    <!-- Tab Navigation -->
    <ul class="nav nav-tabs mb-4">
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'dashboard' }" 
          @click="activeTab = 'dashboard'"
        >
          <i class="bi bi-speedometer2"></i> Dashboard
        </button>
      </li>
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'history' }" 
          @click="activeTab = 'history'"
        >
          <i class="bi bi-clock-history"></i> History
        </button>
      </li>
      <li class="nav-item">
        <button 
          class="nav-link" 
          :class="{ active: activeTab === 'analytics' }" 
          @click="activeTab = 'analytics'"
        >
          <i class="bi bi-graph-up"></i> Analytics
        </button>
      </li>
    </ul>

    <!-- Tab Content: Dashboard -->
    <div v-show="activeTab === 'dashboard'">
      <div class="container-fluid py-4">
        <h2 class="text-primary">
          <i class="bi bi-person-circle"></i> Welcome <span class="fw-bold">{{ $store.state.name || 'Admin' }}</span>
        </h2>
        
        <!-- Stats Cards -->
        <div class="row mb-4">
          <div class="col-md-4">
            <div class="card text-white bg-primary mb-3 shadow-sm">
              <div class="card-body">
                <h5 class="card-title"><i class="bi bi-people-fill"></i> Total Doctors</h5>
                <p class="card-text fs-2">{{ stats.total_doctors }}</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-white bg-success mb-3 shadow-sm">
              <div class="card-body">
                <h5 class="card-title"><i class="bi bi-person-wheelchair"></i> Total Patients</h5>
                <p class="card-text fs-2">{{ stats.total_patients }}</p>
              </div>
            </div>
          </div>
          <div class="col-md-4">
            <div class="card text-white bg-warning text-dark mb-3 shadow-sm">
              <div class="card-body">
                <h5 class="card-title"><i class="bi bi-calendar-check"></i> Total Appointments</h5>
                <p class="card-text fs-2">{{ stats.total_appointments }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- Upcoming Appointments -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow">
              <div class="card-header bg-white border-left-warning">
                <h5 class="mb-0 text-primary">Upcoming Appointments</h5>
              </div>
              <div class="card-body">
                <div class="table-responsive">
                  <table class="table table-hover align-middle">
                    <thead class="table-light">
                      <tr>
                        <th>ID</th>
                        <th>Patient Name</th>
                        <th>Doctor Name</th>
                        <th>Department</th>
                        <th>Date</th>
                        <th>Status</th>
                        <th>Patient History</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="appt in upcomingAppointments" :key="appt.appointment_id">
                        <td>{{ appt.appointment_code }}</td>
                        <td>{{ appt.patient_name }}</td>
                        <td>{{ appt.doctor_name }}</td>
                        <td><span class="badge bg-info text-dark">{{ appt.department }}</span></td>
                        <td>{{ appt.date }}</td>
                        <td><span class="badge bg-warning text-dark">{{ appt.status }}</span></td>
                        <td>
                          <button class="btn btn-sm btn-outline-primary" @click="viewPatientHistory(appt.patient_id)">
                            <i class="bi bi-eye"></i> View
                          </button>
                        </td>
                      </tr>
                      <tr v-if="upcomingAppointments.length === 0">
                        <td colspan="7" class="text-center text-muted">No upcoming appointments found.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Manage Doctors -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow">
              <div class="card-header bg-white d-flex justify-content-between align-items-center">
                <h5 class="mb-0 text-primary">Manage Doctors</h5>
                <button class="btn btn-sm btn-primary" data-bs-toggle="modal" data-bs-target="#addDoctorModal" title="Register a new doctor">
                  <i class="bi bi-plus-circle"></i> Add New
                </button>
              </div>
              <div class="card-body">
                <div class="input-group mb-3">
                  <span class="input-group-text"><i class="bi bi-search"></i></span>
                  <input v-model="docSearch" @input="searchDoctors" type="text" class="form-control" placeholder="Search Doctor Name...">
                </div>
                
                <div class="table-responsive">
                  <table class="table table-hover align-middle">
                    <thead class="table-light">
                      <tr>
                        <th>Name</th>
                        <th>Specialization</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="doc in doctors" :key="doc.id" :class="{'table-secondary': doc.is_blacklisted}">
                        <td>
                          <strong>{{ doc.name }}</strong><br>
                          <small class="text-muted">{{ doc.code }} | {{ doc.mobile }}</small>
                        </td>
                        <td>{{ doc.specialization }}</td>
                        <td>
                          <span v-if="doc.is_blacklisted" class="badge bg-dark">Blocked</span>
                          <span v-else class="badge bg-success">Active</span>
                        </td>
                        <td>
                          <button class="btn btn-sm btn-warning me-2" @click="openEditModal(doc, 'doctor')" title="Edit Details">
                            <i class="bi bi-pencil-square"></i>
                          </button>
                          <button 
                            class="btn btn-sm me-2" 
                            :class="doc.is_blacklisted ? 'btn-secondary' : 'btn-dark'"
                            @click="toggleBlacklist(doc.user_id, 'doctor')" 
                            :title="doc.is_blacklisted ? 'Unblock User' : 'Block User'"
                          >
                            <i class="bi bi-slash-circle"></i>
                          </button>
                          <button class="btn btn-sm btn-outline-danger" @click="removeDoctor(doc.id)" title="Delete Permanently">
                            <i class="bi bi-trash"></i>
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Manage Patients -->
        <div class="row mb-4">
          <div class="col-12">
            <div class="card shadow">
              <div class="card-header bg-white">
                <h5 class="mb-0 text-success">Manage Patients</h5>
              </div>
              <div class="card-body">
                <div class="input-group mb-3">
                  <span class="input-group-text"><i class="bi bi-search"></i></span>
                  <input v-model="patientSearch" @input="searchPatients" type="text" class="form-control" placeholder="Search Patient Name...">
                </div>

                <div class="table-responsive">
                  <table class="table table-hover align-middle">
                    <thead class="table-light">
                      <tr>
                        <th>Name</th>
                        <th>Contact</th>
                        <th>Status</th>
                        <th>Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="pat in patients" :key="pat.id" :class="{'table-secondary': pat.is_blacklisted}">
                        <td>{{ pat.name }}</td>
                        <td>
                          <small class="d-block">{{ pat.email }}</small>
                          <small class="text-muted">{{ pat.mobile }}</small>
                        </td>
                        <td>
                          <span v-if="pat.is_blacklisted" class="badge bg-dark">Blocked</span>
                          <span v-else class="badge bg-success">Active</span>
                        </td>
                        <td>
                          <button class="btn btn-sm btn-warning me-2" @click="openEditModal(pat, 'patient')" title="Edit Details">
                            <i class="bi bi-pencil-square"></i>
                          </button>
                          <button 
                            class="btn btn-sm me-2" 
                            :class="pat.is_blacklisted ? 'btn-secondary' : 'btn-dark'"
                            @click="toggleBlacklist(pat.user_id, 'patient')" 
                            :title="pat.is_blacklisted ? 'Unblock User' : 'Block User'"
                          >
                            <i class="bi bi-slash-circle"></i>
                          </button>
                          <button class="btn btn-sm btn-outline-danger" @click="removePatient(pat.id)" title="Delete Permanently">
                            <i class="bi bi-trash"></i>
                          </button>
                        </td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Tab Content: History -->
    <div v-show="activeTab === 'history'">
      <AdminHistory />
    </div>

    <!-- Tab Content: Analytics -->
    <div v-show="activeTab === 'analytics'">
      <AdminAnalytics />
    </div>

    <!-- Modals (remain the same) -->
    <div class="modal fade" id="addDoctorModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title">Register New Doctor</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitNewDoctor">
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Username</label>
                  <input v-model="newDoc.username" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Password</label>
                  <input v-model="newDoc.password" type="password" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Full Name</label>
                  <input v-model="newDoc.name" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Email</label>
                  <input v-model="newDoc.email" type="email" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Mobile</label>
                  <input v-model="newDoc.mobile" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Doctor Code</label>
                  <input v-model="newDoc.doctor_code" type="text" class="form-control" required placeholder="e.g. DOC-005">
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Specialization</label>
                  <input v-model="newDoc.specialization" type="text" class="form-control" required>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Department ID <small class="text-muted">(1=Cardiology, 2=Neurology, etc.)</small></label>
                  <input 
                    v-model.number="newDoc.department_id" 
                    type="number" 
                    class="form-control" 
                    placeholder="e.g. 2" 
                    min="1" 
                    required
                  >
                </div>
              </div>
              <div class="modal-footer">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-primary">Register Doctor</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="historyModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-xl">
        <div class="modal-content border-0">
          <div class="modal-header border-bottom-0 pb-0">
            <h3 class="modal-title">Patient History</h3>
            <button type="button" class="btn btn-outline-primary px-4 rounded-pill" data-bs-dismiss="modal">back</button>
          </div>

          <div class="modal-body pt-2">
            <div class="mb-4 text-dark">
              <p class="mb-1 fs-5">Patient Name: <span class="fw-normal">{{ selectedPatientName }}</span></p>
              <div v-if="selectedPatientHistory.length > 0">
                <p class="mb-1">Doctors' Name: {{ selectedPatientHistory[0].doctor_name }}</p>
                <p class="mb-0">Department: {{ selectedPatientHistory[0].department }}</p>
              </div>
            </div>

            <div class="table-responsive">
              <table class="table table-bordered border-dark" style="border: 2px solid black;">
                <thead style="border-bottom: 2px solid black;">
                  <tr>
                    <th class="py-3 ps-3">Visit No.</th>
                    <th class="py-3">Visit Type</th>
                    <th class="py-3">Tests Done</th>
                    <th class="py-3">Diagnosis</th>
                    <th class="py-3">Prescription</th>
                    <th class="py-3">Medicines</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="visit in selectedPatientHistory" :key="visit.visit_no">
                    <td class="ps-3 py-3">{{ visit.visit_no }}.</td>
                    <td class="py-3">{{ visit.visit_type }}</td>
                    <td class="py-3">{{ visit.tests_done }}</td>
                    <td class="py-3" style="max-width: 200px;">
                      {{ visit.diagnosis }}
                    </td>
                    <td class="py-3">{{ visit.prescription }}</td>
                    <td class="py-3">{{ visit.medicines }}</td>
                  </tr>
                  
                  <tr v-if="selectedPatientHistory.length === 0">
                    <td colspan="6" class="text-center py-4 text-muted">
                      No history records found.
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="modal fade" id="editUserModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header bg-warning">
            <h5 class="modal-title">Edit {{ editMode === 'doctor' ? 'Doctor' : 'Patient' }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="submitEdit">
              <div class="mb-3">
                <label class="form-label">Full Name</label>
                <input v-model="editData.name" type="text" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Email</label>
                <input v-model="editData.email" type="email" class="form-control" required>
              </div>
              <div class="mb-3">
                <label class="form-label">Mobile</label>
                <input v-model="editData.mobile" type="text" class="form-control" required>
              </div>
              
              <div v-if="editMode === 'doctor'">
                <div class="mb-3">
                  <label class="form-label">Specialization</label>
                  <input v-model="editData.specialization" type="text" class="form-control">
                </div>
                <div class="mb-3">
                  <label class="form-label">Consultation Fee</label>
                  <input v-model="editData.consultation_fee" type="number" class="form-control">
                </div>
              </div>

              <div class="d-grid">
                <button type="submit" class="btn btn-warning">Save Changes</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import { Modal } from 'bootstrap';
import AdminHistory from './AdminHistory.vue';
import AdminAnalytics from './AdminAnalytics.vue';

export default {
  name: 'AdminDashboard',
  components: {
    AdminHistory,
    AdminAnalytics
  },
  data() {
    return {
      activeTab: 'dashboard',  // NEW: Track active tab
      stats: { total_doctors: 0, total_patients: 0, total_appointments: 0 },
      docSearch: '',
      patientSearch: '',
      doctors: [],
      patients: [],
      upcomingAppointments: [],
      selectedPatientName: '',
      selectedPatientHistory: [],
      // New Doctor Form
      newDoc: {
        username: '', password: '', name: '', email: '', mobile: '',
        doctor_code: '', specialization: '', department_id: '', consultation_fee: 500
      },

      // Edit Data
      editMode: '', // 'doctor' or 'patient'
      editData: {} 
    }
  },
  methods: {
    async fetchDashboardData() {
      try {
        // 1. Get Stats (Cards)
        const statsRes = await this.$axios.get('/api/admin/dashboard');
        this.stats = statsRes.data;

        // 2. Get Appointments (Table)
        const histRes = await this.$axios.get('/api/admin/appointments/history');
        
        // Filter only 'booked' status and show top 5
        this.upcomingAppointments = histRes.data
          .filter(a => a.status === 'booked')
          .slice(0, 5);

      } catch (err) { console.error("Error fetching data", err); }
    },


    async viewPatientHistory(patientId) {
      try {
          // 1. Find the patient name from the upcoming list to show in header
          const patient = this.upcomingAppointments.find(p => p.patient_id === patientId);
          this.selectedPatientName = patient ? patient.patient_name : 'Patient';

          // 2. Fetch Data
          const res = await this.$axios.get(`/api/admin/patient/${patientId}/history`);
          this.selectedPatientHistory = res.data;

          // 3. Show Modal
          const modal = new Modal(document.getElementById('historyModal'));
          modal.show();
      } catch (err) { 
          console.error(err);
          alert("Error fetching history"); 
      }
    },

    async searchDoctors() {
      try {
        const query = this.docSearch.trim() === '' ? '' : `?q=${this.docSearch}`;
        const res = await this.$axios.get(`/api/admin/doctors/search${query}`);
        this.doctors = res.data;
      } catch (err) { console.error(err); }
    },

    async searchPatients() {
      try {
        const query = this.patientSearch.trim() === '' ? '' : `?q=${this.patientSearch}`;
        const res = await this.$axios.get(`/api/admin/patients/search${query}`);
        this.patients = res.data;
      } catch (err) { console.error(err); }
    },

    async submitNewDoctor() {
      try {
        // CRITICAL: Convert department_id to Number
        const payload = {
          username: this.newDoc.username.trim(),
          password: this.newDoc.password,
          name: this.newDoc.name.trim(),
          email: this.newDoc.email.trim(),
          mobile: this.newDoc.mobile.trim(),
          doctor_code: this.newDoc.doctor_code.trim().toUpperCase(),
          specialization: this.newDoc.specialization.trim(),
          department_id: Number(this.newDoc.department_id),  // ← THIS FIXES EVERYTHING
          consultation_fee: 800
        };

        // Debug: See what is being sent
        console.log("Sending doctor data:", payload);

        const res = await this.$axios.post('/api/admin/doctor', payload);

        alert("Doctor added successfully!");
        
        // Close modal
        const modal = Modal.getInstance(document.getElementById('addDoctorModal'));
        modal.hide();

        // Reset form
        this.newDoc = {
          username: '', password: '', name: '', email: '', mobile: '',
          doctor_code: '', specialization: '', department_id: ''
        };

        // Refresh data
        this.searchDoctors();
        this.fetchDashboardData();

      } catch (err) {
        const msg = err.response?.data?.msg || err.response?.data?.error || "Unknown error";
        alert("Failed to add doctor: " + msg);
        console.error("Add doctor error:", err.response?.data);
      }
    },

    async removeDoctor(id) {
      if(!confirm("Delete this doctor? This cannot be undone.")) return;
      try {
        await this.$axios.delete(`/api/admin/doctor/${id}`);
        this.searchDoctors();
        this.fetchDashboardData();
      } catch (err) { alert("Failed to delete"); }
    },

    async removePatient(id) {
      if(!confirm("Delete this patient?")) return;
      try {
        await this.$axios.delete(`/api/admin/patient/${id}`);
        this.searchPatients();
        this.fetchDashboardData();
      } catch (err) { alert("Failed to delete"); }
    },

    // --- NEW: EDIT LOGIC ---
    openEditModal(user, type) {
      this.editMode = type;
      this.editData = { ...user }; // Clone data
      const modal = new Modal(document.getElementById('editUserModal'));
      modal.show();
    },

    async submitEdit() {
      try {
        const url = `/api/admin/${this.editMode}/${this.editData.id}`;
        await this.$axios.put(url, this.editData);
        alert("Updated Successfully!");
        const modal = Modal.getInstance(document.getElementById('editUserModal'));
        modal.hide();
        
        // Refresh lists
        this.searchDoctors();
        this.searchPatients();
      } catch (err) {
        alert("Update failed");
      }
    },

    // --- NEW: BLACKLIST LOGIC ---
    async toggleBlacklist(userId, type) {
      try {
        await this.$axios.put(`/api/admin/user/${userId}/blacklist`, {});
        
        // Refresh specific list
        if(type === 'doctor') this.searchDoctors();
        else this.searchPatients();
        
      } catch (err) { alert("Action failed"); }
    }
  },
  mounted() {
    this.fetchDashboardData();
    this.searchDoctors();
    this.searchPatients();
  }
}
</script>