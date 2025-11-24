<template>
  <div>
    <div class="container-fluid py-4">
      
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

      <div class="row">
        
        <div class="col-lg-6 mb-4">
          <div class="card shadow">
            <div class="card-header bg-white d-flex justify-content-between align-items-center">
              <h5 class="mb-0">Manage Doctors</h5>
              <button class="btn btn-sm btn-primary" data-bs-toggle="modal" data-bs-target="#addDoctorModal">
                <i class="bi bi-plus-circle"></i> Add New
              </button>
            </div>
            <div class="card-body">
              <div class="input-group mb-3">
                <span class="input-group-text"><i class="bi bi-search"></i></span>
                <input v-model="docSearch" @input="searchDoctors" type="text" class="form-control" placeholder="Search by Name or Specialization">
              </div>
              
              <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
                <table class="table table-hover align-middle">
                  <thead class="table-light">
                    <tr>
                      <th>Code</th>
                      <th>Name</th>
                      <th>Spec</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="doc in doctors" :key="doc.id">
                      <td><span class="badge bg-secondary">{{ doc.code }}</span></td>
                      <td>{{ doc.name }}</td>
                      <td>{{ doc.specialization }}</td>
                      <td>
                        <button class="btn btn-sm btn-outline-danger" @click="removeDoctor(doc.id)">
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

        <div class="col-lg-6 mb-4">
          <div class="card shadow">
            <div class="card-header bg-white">
              <h5 class="mb-0">Manage Patients</h5>
            </div>
            <div class="card-body">
              <div class="input-group mb-3">
                <span class="input-group-text"><i class="bi bi-search"></i></span>
                <input v-model="patientSearch" @input="searchPatients" type="text" class="form-control" placeholder="Search by Name or Mobile">
              </div>

              <div class="table-responsive" style="max-height: 300px; overflow-y: auto;">
                <table class="table table-hover align-middle">
                  <thead class="table-light">
                    <tr>
                      <th>Name</th>
                      <th>Contact</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="pat in patients" :key="pat.id">
                      <td>{{ pat.name }}</td>
                      <td>
                        <small class="d-block">{{ pat.email }}</small>
                        <small class="text-muted">{{ pat.mobile }}</small>
                      </td>
                      <td>
                        <button class="btn btn-sm btn-outline-danger" @click="removePatient(pat.id)">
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

    <div class="modal fade" id="addDoctorModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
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
                  <label class="form-label">Doctor Code (ID)</label>
                  <input v-model="newDoc.doctor_code" type="text" class="form-control" placeholder="e.g. DOC-001" required>
                </div>
                
                <div class="col-md-6 mb-3">
                  <label class="form-label">Specialization</label>
                  <input v-model="newDoc.specialization" type="text" class="form-control" required>
                </div>
                
                <div class="col-md-6 mb-3">
                  <label class="form-label">Department ID</label>
                  <input v-model="newDoc.department_id" type="number" class="form-control" required placeholder="Enter ID (1, 2...)">
                  <small class="text-muted">Ensure Department exists first.</small>
                </div>

                <div class="col-md-6 mb-3">
                   <label class="form-label">Consultation Fee</label>
                   <input v-model="newDoc.consultation_fee" type="number" class="form-control" required>
                </div>
              </div>
              
              <div class="modal-footer px-0 pb-0">
                <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                <button type="submit" class="btn btn-primary">Register Doctor</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script>
import axios from 'axios';
import { Modal } from 'bootstrap'; // Import Bootstrap Modal logic

export default {
  name: 'AdminDashboard',
  data() {
    return {
      stats: { total_doctors: 0, total_patients: 0, total_appointments: 0 },
      docSearch: '',
      patientSearch: '',
      doctors: [],
      patients: [],
      // Form Data for new doctor
      newDoc: {
        username: '', password: '', name: '', email: '', mobile: '',
        address: 'Hospital', pin_code: '000000',
        doctor_code: '', specialization: '', department_id: '', consultation_fee: 500
      }
    }
  },
  methods: {
    // 1. Fetch Stats
    async fetchStats() {
      try {
        const res = await axios.get('http://127.0.0.1:5000/api/admin/dashboard', {
          headers: { Authorization: this.$store.state.token }
        });
        this.stats = res.data;
      } catch (err) {
        console.error("Stats Error", err);
      }
    },

    // 2. Search Logic
    async searchDoctors() {
      if(this.docSearch.length < 2) return;
      try {
        const res = await axios.get(`http://127.0.0.1:5000/api/admin/doctors/search?q=${this.docSearch}`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.doctors = res.data;
      } catch (err) { console.error(err); }
    },

    async searchPatients() {
      if(this.patientSearch.length < 2) return;
      try {
        const res = await axios.get(`http://127.0.0.1:5000/api/admin/patients/search?q=${this.patientSearch}`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.patients = res.data;
      } catch (err) { console.error(err); }
    },

    // 3. Add Doctor
    async submitNewDoctor() {
      try {
        await axios.post('http://127.0.0.1:5000/api/admin/doctor', this.newDoc, {
          headers: { Authorization: this.$store.state.token }
        });
        
        alert("Doctor Added Successfully!");
        
        // Close Modal via JS
        const modalElement = document.getElementById('addDoctorModal');
        const modalInstance = Modal.getInstance(modalElement);
        modalInstance.hide();
        
        // Reset form
        this.newDoc = { username: '', password: '', name: '', email: '', mobile: '', doctor_code: '', specialization: '', department_id: '' };
        
        // Refresh stats/lists
        this.fetchStats();
      } catch (err) {
        alert(err.response?.data?.msg || "Error adding doctor");
      }
    },

    // 4. Remove Doctor Logic
    async removeDoctor(id) {
      if(!confirm("Are you sure? This will delete the doctor and their user account.")) return;
      try {
        await axios.delete(`http://127.0.0.1:5000/api/admin/doctor/${id}`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.searchDoctors(); // Refresh list
        this.fetchStats();
      } catch (err) { alert("Failed to delete"); }
    },

    async removePatient(id) {
      if(!confirm("Are you sure?")) return;
      try {
        await axios.delete(`http://127.0.0.1:5000/api/admin/patient/${id}`, {
          headers: { Authorization: this.$store.state.token }
        });
        this.searchPatients();
        this.fetchStats();
      } catch (err) { alert("Failed to delete"); }
    }
  },
  mounted() {
    this.fetchStats();
    // Load some initial data
    this.docSearch = ' '; // Trigger "all" search roughly
    this.searchDoctors();
    this.patientSearch = ' '; 
    this.searchPatients();
  }
}
</script>