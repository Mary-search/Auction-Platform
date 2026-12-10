// Domaine de l'État — Shared Frontend Utilities (Countdown, Formatting, Toasts)

window.formatMAD = function (value) {
  const num = Number(value || 0);
  return Math.round(num).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
};

// Alpine component for live countdown timers
document.addEventListener('alpine:init', () => {
  Alpine.data('countdownTimer', (isoEnd, compact = false) => ({
    remainingText: '--:--:--',
    isUrgent: false,
    isEnded: false,
    interval: null,
    targetMs: new Date(isoEnd).getTime(),

    init() {
      this.tick();
      this.interval = setInterval(() => this.tick(), 1000);
    },

    destroy() {
      if (this.interval) clearInterval(this.interval);
    },

    tick() {
      const diff = Math.max(0, Math.floor((this.targetMs - Date.now()) / 1000));
      if (diff <= 0) {
        this.isEnded = true;
        this.isUrgent = true;
        this.remainingText = '00:00:00';
        if (this.interval) clearInterval(this.interval);
        return;
      }

      this.isUrgent = diff < 300; // < 5 minutes

      const days = Math.floor(diff / 86400);
      const hours = Math.floor((diff % 86400) / 3600);
      const mins = Math.floor((diff % 3600) / 60);
      const secs = diff % 60;
      const pad = (n) => String(n).padStart(2, '0');

      if (compact) {
        if (days > 0) {
          this.remainingText = `${days}j`;
        } else if (hours > 0) {
          this.remainingText = `${hours}h`;
        } else {
          this.remainingText = `${mins}m`;
        }
      } else if (days > 0) {
        this.remainingText = `${days}J ${pad(hours)}h ${pad(mins)}m`;
      } else {
        this.remainingText = `${pad(hours)}:${pad(mins)}:${pad(secs)}`;
      }
    }
  }));

  Alpine.data('toastManager', () => ({
    toasts: [],
    add(message, type = 'info') {
      const id = Date.now() + Math.random();
      this.toasts.push({ id, message, type });
      setTimeout(() => this.remove(id), 5000);
    },
    remove(id) {
      this.toasts = this.toasts.filter((t) => t.id !== id);
    }
  }));
});

window.showToast = function (message, type = 'info') {
  window.dispatchEvent(new CustomEvent('domaine-toast', { detail: { message, type } }));
};
