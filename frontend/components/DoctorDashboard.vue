<template>
  <div>
    <h2>Doctor Dashboard</h2>
    <div>
      <h3>Upcoming Appointments</h3>
      <ul>
        <li v-for="appt in appointments" :key="appt.id">
          {{ appt.patient_name }} on {{ appt.date }} at {{ appt.time }} [{{ appt.status }}]
          <button @click="completeAppointment(appt.id)">Complete</button>
          <button @click="cancelAppointment(appt.id)">Cancel</button>
          <button @click="showDetails(appt.id)">Details</button>
        </li>
      </ul>
    </div>
    <div v-if="selectedPatient">
      <h3>Patient History: {{ selectedPatient.name }}</h3>
      <ul>
        <li v-for="entry in patientHistory" :key="entry.appointment_id">
          Date: {{ entry.date }}, Dx: {{ entry.diagnosis }}, Rx: {{ entry.prescription }}
        </li>
      </ul>
    </div>
  </div>
</template>

<script>
export default {
  data() { 
    return {
      appointments: [],
      selectedPatient: null,
      patientHistory: []
    }
  },
  methods: {
    async fetchAppointments() {
      const res = await fetch('/api/doctor/dashboard?doctor_id=' + localStorage.getItem('doctor_id'), {
        headers: { Authorization: localStorage.getItem('token') }
      });
      this.appointments = await res.json();
    },
    async completeAppointment(id) {
      await fetch(`/api/doctor/appointment/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: localStorage.getItem('token') },
        body: JSON.stringify({ status: 'completed' })
      });
      this.fetchAppointments();
    },
    async cancelAppointment(id) {
      await fetch(`/api/doctor/appointment/${id}/status`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json', Authorization: localStorage.getItem('token') },
        body: JSON.stringify({ status: 'cancelled' })
      });
      this.fetchAppointments();
    },
    async showDetails(id) {
      // Fetch patient details/history for this appointment
      const appointment = this.appointments.find(a => a.id === id);
      const patientId = appointment ? appointment.patient_id : null;
      if (patientId) {
        const res = await fetch(`/api/doctor/patient/${patientId}/history?doctor_id=` + localStorage.getItem('doctor_id'), {
          headers: { Authorization: localStorage.getItem('token') }
        });
        this.patientHistory = await res.json();
        this.selectedPatient = appointment;
      }
    }
  },
  mounted() { this.fetchAppointments(); }
}
</script>
