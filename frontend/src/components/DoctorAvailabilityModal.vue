<template>
  <div class="modal fade" ref="modalRef" tabindex="-1" data-bs-backdrop="static">
    <div class="modal-dialog modal-dialog-centered modal-lg">
      <div class="modal-content border-0 shadow-lg">
        
        <div class="modal-header bg-primary text-white border-0">
          <div>
            <h5 class="modal-title fw-bold mb-1">
              <i class="bi" :class="isPatient ? 'bi-calendar-check' : 'bi-calendar-week'"></i> 
              {{ isPatient ? 'Book Appointment' : 'Manage Your Availability' }}
            </h5>
            <p class="mb-0 small opacity-75">
              {{ isPatient ? `Select a slot with Dr. ${doctorName}` : 'Set your schedule for the next 7 days' }}
            </p>
          </div>
          <button type="button" class="btn-close btn-close-white" @click="hideModal"></button>
        </div>

        <div class="modal-body p-4">
          
          <div v-if="isLoading" class="text-center py-5">
            <div class="spinner-border text-primary mb-3" role="status"></div>
            <p class="text-muted fw-medium">Loading schedule...</p>
          </div>

          <div v-else>
            <div class="alert alert-info border-0 mb-4" role="alert">
              <i class="bi bi-info-circle-fill me-2"></i>
              <span v-if="isPatient">Please select a time slot to book.</span>
              <span v-else>Click to toggle availability. Green = Available.</span>
            </div>

            <div class="row g-3">
              <div v-for="day in days" :key="day.isoDate" class="col-12">
                <div class="card border-0 shadow-sm h-100">
                  <div class="card-body p-3">
                    <div class="row align-items-center g-2">
                      
                      <div class="col-12 col-md-3 text-center text-md-start mb-2 mb-md-0">
                        <div class="d-flex align-items-center justify-content-center justify-content-md-start">
                          <div class="bg-primary bg-opacity-10 rounded p-2 me-2">
                            <i class="bi bi-calendar3 text-primary fs-5"></i>
                          </div>
                          <div>
                            <div class="fw-bold text-dark">{{ day.displayDate }}</div>
                            <div class="badge bg-secondary bg-opacity-25 text-dark">{{ day.dayName }}</div>
                          </div>
                        </div>
                      </div>

                      <div class="col-6 col-md-4">
                        <button
                          @click="handleSlotClick(day, 'morning')"
                          class="btn w-100 py-2 fw-semibold position-relative"
                          :class="getSlotClass(day, 'morning')"
                          :disabled="isPatient && !day.morningAvailable"
                        >
                          <i v-if="isSlotSelected(day, 'morning')" class="bi bi-check-circle-fill me-1"></i>
                          <span>Morning</span>
                          <div class="small opacity-75">08:00 - 12:00</div>
                        </button>
                      </div>

                      <div class="col-6 col-md-4">
                        <button
                          @click="handleSlotClick(day, 'evening')"
                          class="btn w-100 py-2 fw-semibold position-relative"
                          :class="getSlotClass(day, 'evening')"
                          :disabled="isPatient && !day.eveningAvailable"
                        >
                          <i v-if="isSlotSelected(day, 'evening')" class="bi bi-check-circle-fill me-1"></i>
                          <span>Evening</span>
                          <div class="small opacity-75">16:00 - 21:00</div>
                        </button>
                      </div>

                    </div>
                  </div>
                </div>
              </div>
            </div>
            
            <div v-if="isPatient && selectedBooking.date" class="mt-4 animate__animated animate__fadeIn">
                <label class="form-label fw-bold">Reason for Visit</label>
                <textarea v-model="bookingReason" class="form-control" rows="2" placeholder="Briefly describe your issue..."></textarea>
            </div>

          </div>
        </div>

        <div class="modal-footer border-0 bg-light">
          <div class="w-100 d-flex justify-content-between align-items-center">
            <button @click="hideModal" class="btn btn-outline-secondary px-4">Cancel</button>
            
            <button 
              v-if="!isPatient"
              @click="saveAvailability" 
              class="btn btn-primary px-5" 
              :disabled="isSaving || isLoading"
            >
              <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
              {{ isSaving ? 'Saving...' : 'Update Schedule' }}
            </button>

            <button 
              v-else
              @click="confirmBooking" 
              class="btn btn-success px-5" 
              :disabled="!selectedBooking.date || isSaving"
            >
              <span v-if="isSaving" class="spinner-border spinner-border-sm me-2"></span>
              {{ isSaving ? 'Booking...' : 'Confirm Booking' }}
            </button>
          </div>
        </div>

      </div>
    </div>
  </div>
</template>

<script>
import { Modal } from 'bootstrap';

export default {
  name: 'DoctorAvailabilityModal',
  props: {
    isPatient: { type: Boolean, default: false },
    doctorId: { type: Number, default: null },
    doctorName: { type: String, default: '' }
  },
  data() {
    return {
      days: [],
      modalInstance: null,
      isSaving: false,
      isLoading: false,
      // For Patient Mode
      selectedBooking: { date: null, slot: null },
      bookingReason: ''
    };
  },
  mounted() {
    this.modalInstance = new Modal(this.$refs.modalRef);
  },
  methods: {
    async open() {
      this.selectedBooking = { date: null, slot: null };
      this.bookingReason = '';
      this.generateDays(); 
      this.modalInstance.show();
      await this.fetchAvailability();
    },
    
    hideModal() {
      this.modalInstance.hide();
    },

    generateDays() {
      const today = new Date();
      today.setHours(0, 0, 0, 0);
      
      const newDays = [];
      const dayNames = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];

      for (let i = 0; i < 7; i++) {
        const date = new Date(today);
        date.setDate(today.getDate() + i);
        
        const displayDate = date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short' });
        
        // FIX: Use local time for ISO date string to avoid timezone shifts
        // This ensures "2025-11-30" stays "2025-11-30" even in IST/UTC+5:30
        const offset = date.getTimezoneOffset();
        const localDate = new Date(date.getTime() - (offset * 60 * 1000));
        const isoDate = localDate.toISOString().split('T')[0];

        newDays.push({
          isoDate: isoDate,
          displayDate: displayDate,
          dayName: dayNames[date.getDay()],
          // Doctor Mode State
          morning: false, 
          evening: false,
          // Patient Mode State (Available from DB)
          morningAvailable: false,
          eveningAvailable: false
        });
      }
      this.days = newDays;
    },

    async fetchAvailability() {
      this.isLoading = true;
      try {
        const url = this.isPatient 
            ? `/api/patient/doctor/${this.doctorId}/availability`
            : '/api/doctor/availability';
            
        const response = await this.$axios.get(url);
        
        let availData = [];
        if (this.isPatient) {
          const raw = response.data.availability || {};
          console.log('Patient Raw:', raw); // DEBUG
          
          availData = Object.entries(raw).map(([date, data]) => ({
            date: date,
            slots: Array.isArray(data.slots) ? data.slots : data // Handle both formats
          }));
        } else {
          availData = Array.isArray(response.data) ? response.data : [];
        }

        console.log(' Processed availData:', availData); // DEBUG

        this.days.forEach(day => {
          const serverDay = availData.find(d => d.date === day.isoDate);
          const slots = serverDay ? serverDay.slots : [];
          
          console.log(`Day ${day.isoDate}:`, slots); // DEBUG
          
          if (this.isPatient) {
            day.morningAvailable = slots.includes('08:00 - 12:00');
            day.eveningAvailable = slots.includes('16:00 - 21:00');
            console.log(`Available - Morning: ${day.morningAvailable}, Evening: ${day.eveningAvailable}`);
          } else {
            day.morning = slots.includes('08:00 - 12:00');
            day.evening = slots.includes('16:00 - 21:00');
          }
        });

      } catch (err) {
        console.error("❌ Error:", err.response?.data || err);
      } finally {
        this.isLoading = false;
      }
    },

    // Unified Click Handler
    handleSlotClick(day, period) {
        if (this.isPatient) {
            // Patient: Single Selection Logic
            const slotString = period === 'morning' ? '08:00 - 12:00' : '16:00 - 21:00';
            
            // Toggle off if clicking same
            if (this.selectedBooking.date === day.isoDate && this.selectedBooking.slot === slotString) {
                this.selectedBooking = { date: null, slot: null };
            } else {
                this.selectedBooking = { date: day.isoDate, slot: slotString };
            }
        } else {
            // Doctor: Multi-toggle Logic
            if (period === 'morning') day.morning = !day.morning;
            if (period === 'evening') day.evening = !day.evening;
        }
    },

    getSlotClass(day, period) {
        if (this.isPatient) {
            const slotString = period === 'morning' ? '08:00 - 12:00' : '16:00 - 21:00';
            const isAvailable = period === 'morning' ? day.morningAvailable : day.eveningAvailable;
            const isSelected = this.selectedBooking.date === day.isoDate && this.selectedBooking.slot === slotString;

            if (!isAvailable) return 'btn-outline-danger disabled opacity-50';
            if (isSelected) return 'btn-success text-white shadow';
            return 'btn-outline-success';
        } else {
            // Doctor styling
            const isActive = period === 'morning' ? day.morning : day.evening;
            return isActive ? 'btn-success' : 'btn-outline-danger';
        }
    },

    isSlotSelected(day, period) {
        if (this.isPatient) {
            const slotString = period === 'morning' ? '08:00 - 12:00' : '16:00 - 21:00';
            return this.selectedBooking.date === day.isoDate && this.selectedBooking.slot === slotString;
        }
        return false; // Not used for doctor visual
    },

    // Doctor Action
    async saveAvailability() {
      this.isSaving = true;
      const payload = this.days.filter(d => d.morning || d.evening).map(d => ({
          date: d.isoDate,
          slots: [...(d.morning ? ['08:00 - 12:00'] : []), ...(d.evening ? ['16:00 - 21:00'] : [])]
      }));

      try {
        await this.$axios.post('/api/doctor/availability', { availability: payload });
        alert('Availability updated!');
        this.hideModal();
        this.$emit('updated');
      } catch (err) {
        alert('Failed to save.');
      } finally {
        this.isSaving = false;
      }
    },

    // Patient Action
    confirmBooking() {
        this.$emit('book', {
            date: this.selectedBooking.date,
            slot: this.selectedBooking.slot,
            reason: this.bookingReason
        });
    }
  }
}
</script>