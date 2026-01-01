// ============================================
// Custom Effects and Interactions
// ============================================

document.addEventListener("DOMContentLoaded", function () {
  // ============================================
  // Smooth Scroll for Internal Links
  // ============================================
  document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
    anchor.addEventListener("click", function (e) {
      e.preventDefault();
      const target = document.querySelector(this.getAttribute("href"));
      if (target) {
        target.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    });
  });

  // ============================================
  // Card Hover Effects with Tilt
  // ============================================
  const cards = document.querySelectorAll(".card");
  cards.forEach((card) => {
    card.addEventListener("mousemove", function (e) {
      const rect = card.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;

      const centerX = rect.width / 2;
      const centerY = rect.height / 2;

      const rotateX = (y - centerY) / 20;
      const rotateY = (centerX - x) / 20;

      card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-5px)`;
    });

    card.addEventListener("mouseleave", function () {
      card.style.transform =
        "perspective(1000px) rotateX(0) rotateY(0) translateY(0)";
    });
  });

  // ============================================
  // Animated Counter for Statistics
  // ============================================
  function animateCounter(element, target, duration = 2000) {
    const start = 0;
    const increment = target / (duration / 16);
    let current = start;

    const timer = setInterval(() => {
      current += increment;
      if (current >= target) {
        element.textContent = Math.round(target);
        clearInterval(timer);
      } else {
        element.textContent = Math.round(current);
      }
    }, 16);
  }

  // Animate all elements with class 'counter'
  document.querySelectorAll(".counter").forEach((counter) => {
    const target = parseInt(
      counter.getAttribute("data-target") || counter.textContent
    );
    counter.textContent = "0";

    // Use Intersection Observer to trigger animation when visible
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          animateCounter(counter, target);
          observer.unobserve(entry.target);
        }
      });
    });

    observer.observe(counter);
  });

  // ============================================
  // Loading Animation for AJAX Requests
  // ============================================
  function showLoading() {
    const loader = document.createElement("div");
    loader.id = "custom-loader";
    loader.innerHTML = `
            <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; 
                        background: rgba(0,0,0,0.5); display: flex; align-items: center; 
                        justify-content: center; z-index: 9999;">
                <div class="spinner-border text-light" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
            </div>
        `;
    document.body.appendChild(loader);
  }

  function hideLoading() {
    const loader = document.getElementById("custom-loader");
    if (loader) {
      loader.remove();
    }
  }

  // ============================================
  // Interactive Tooltips
  // ============================================
  const tooltipTriggerList = [].slice.call(
    document.querySelectorAll('[data-bs-toggle="tooltip"]')
  );
  tooltipTriggerList.map(function (tooltipTriggerEl) {
    return new bootstrap.Tooltip(tooltipTriggerEl, {
      animation: true,
      delay: { show: 500, hide: 100 },
    });
  });

  // ============================================
  // Ripple Effect on Buttons
  // ============================================
  document.querySelectorAll(".btn").forEach((button) => {
    button.addEventListener("click", function (e) {
      const ripple = document.createElement("span");
      const rect = button.getBoundingClientRect();
      const size = Math.max(rect.width, rect.height);
      const x = e.clientX - rect.left - size / 2;
      const y = e.clientY - rect.top - size / 2;

      ripple.style.width = ripple.style.height = size + "px";
      ripple.style.left = x + "px";
      ripple.style.top = y + "px";
      ripple.classList.add("ripple-effect");

      button.appendChild(ripple);

      setTimeout(() => ripple.remove(), 600);
    });
  });

  // ============================================
  // Chart Animation (if Chart.js is loaded)
  // ============================================
  if (typeof Chart !== "undefined") {
    Chart.defaults.animation = {
      duration: 2000,
      easing: "easeInOutQuart",
    };
  }

  // ============================================
  // Parallax Effect for Headers
  // ============================================
  window.addEventListener("scroll", function () {
    const scrolled = window.pageYOffset;
    const parallaxElements = document.querySelectorAll(".parallax");

    parallaxElements.forEach((element) => {
      const speed = element.getAttribute("data-speed") || 0.5;
      element.style.transform = `translateY(${scrolled * speed}px)`;
    });
  });

  // ============================================
  // Auto-hide Alerts
  // ============================================
  document.querySelectorAll(".alert").forEach((alert) => {
    setTimeout(() => {
      alert.style.transition = "opacity 0.5s ease";
      alert.style.opacity = "0";
      setTimeout(() => alert.remove(), 500);
    }, 5000);
  });

  // ============================================
  // Dynamic Table Row Highlighting
  // ============================================
  document.querySelectorAll("table tbody tr").forEach((row) => {
    row.addEventListener("click", function () {
      // Remove highlight from all rows
      document.querySelectorAll("table tbody tr").forEach((r) => {
        r.classList.remove("table-active");
      });
      // Add highlight to clicked row
      this.classList.add("table-active");
    });
  });

  // ============================================
  // Form Validation with Animation
  // ============================================
  const forms = document.querySelectorAll(".needs-validation");
  forms.forEach((form) => {
    form.addEventListener("submit", function (event) {
      if (!form.checkValidity()) {
        event.preventDefault();
        event.stopPropagation();

        // Shake animation for invalid form
        form.style.animation = "shake 0.5s";
        setTimeout(() => (form.style.animation = ""), 500);
      }
      form.classList.add("was-validated");
    });
  });

  // ============================================
  // Lazy Loading for Images
  // ============================================
  const images = document.querySelectorAll("img[data-src]");
  const imageObserver = new IntersectionObserver((entries, observer) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        const img = entry.target;
        img.src = img.getAttribute("data-src");
        img.removeAttribute("data-src");
        observer.unobserve(img);
      }
    });
  });

  images.forEach((img) => imageObserver.observe(img));

  // ============================================
  // Progress Bar Animation
  // ============================================
  document.querySelectorAll(".progress-bar").forEach((bar) => {
    const width = bar.style.width || bar.getAttribute("aria-valuenow") + "%";
    bar.style.width = "0";

    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          setTimeout(() => {
            bar.style.width = width;
          }, 100);
          observer.unobserve(entry.target);
        }
      });
    });

    observer.observe(bar);
  });

  // ============================================
  // Sidebar Toggle Animation
  // ============================================
  const sidebarToggle = document.querySelector(".sidenav-toggler");
  if (sidebarToggle) {
    sidebarToggle.addEventListener("click", function () {
      const sidebar = document.querySelector(".sidenav");
      sidebar.style.transition = "all 0.3s cubic-bezier(0.4, 0, 0.2, 1)";
    });
  }

  console.log("Custom effects and animations loaded successfully!");
});

// ============================================
// CSS for Ripple Effect
// ============================================
const style = document.createElement("style");
style.textContent = `
    .ripple-effect {
        position: absolute;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.6);
        transform: scale(0);
        animation: ripple-animation 0.6s ease-out;
        pointer-events: none;
    }
    
    @keyframes ripple-animation {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        10%, 30%, 50%, 70%, 90% { transform: translateX(-10px); }
        20%, 40%, 60%, 80% { transform: translateX(10px); }
    }
`;
document.head.appendChild(style);
