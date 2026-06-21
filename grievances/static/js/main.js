/* ==========================================================================
   Smart Grievance System - Interactive JavaScript
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Accessibility Features
    initAccessibility();

    // 2. Alert Notification Dismissal
    initAlerts();

    // 3. Dynamic Charts (for Officer Dashboard)
    initOfficerDashboardCharts();
});

/**
 * Handles text resizing and high contrast mode using localStorage for persistence.
 */
function initAccessibility() {
    const htmlElement = document.documentElement;
    const btnContrast = document.getElementById('btn-contrast');
    const btnSizeNormal = document.getElementById('btn-size-normal');
    const btnSizeIncrease = document.getElementById('btn-size-increase');
    const btnSizeDecrease = document.getElementById('btn-size-decrease');

    // Load saved preferences
    if (localStorage.getItem('theme-contrast') === 'high') {
        htmlElement.classList.add('high-contrast');
    }
    const savedFontSize = localStorage.getItem('theme-font-size');
    if (savedFontSize) {
        htmlElement.classList.remove('font-size-small', 'font-size-large');
        if (savedFontSize !== 'normal') {
            htmlElement.classList.add(`font-size-${savedFontSize}`);
        }
    }

    // Toggle Contrast
    if (btnContrast) {
        btnContrast.addEventListener('click', () => {
            htmlElement.classList.toggle('high-contrast');
            const isHigh = htmlElement.classList.contains('high-contrast');
            localStorage.setItem('theme-contrast', isHigh ? 'high' : 'normal');
        });
    }

    // Font Sizes
    if (btnSizeNormal) {
        btnSizeNormal.addEventListener('click', () => {
            htmlElement.classList.remove('font-size-small', 'font-size-large');
            localStorage.setItem('theme-font-size', 'normal');
        });
    }

    if (btnSizeIncrease) {
        btnSizeIncrease.addEventListener('click', () => {
            htmlElement.classList.remove('font-size-small');
            htmlElement.classList.add('font-size-large');
            localStorage.setItem('theme-font-size', 'large');
        });
    }

    if (btnSizeDecrease) {
        btnSizeDecrease.addEventListener('click', () => {
            htmlElement.classList.remove('font-size-large');
            htmlElement.classList.add('font-size-small');
            localStorage.setItem('theme-font-size', 'small');
        });
    }
}

/**
 * Enables interactive dismissal of alerts/flash messages.
 */
function initAlerts() {
    const closeButtons = document.querySelectorAll('.alert-close');
    closeButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            const alert = e.target.closest('.alert');
            if (alert) {
                alert.style.opacity = '0';
                alert.style.transition = 'opacity 0.3s ease';
                setTimeout(() => {
                    alert.remove();
                }, 300);
            }
        });
    });

    // Auto dismiss success alerts after 5 seconds
    const successAlerts = document.querySelectorAll('.alert-success');
    successAlerts.forEach(alert => {
        setTimeout(() => {
            alert.style.opacity = '0';
            alert.style.transition = 'opacity 0.5s ease';
            setTimeout(() => {
                alert.remove();
            }, 500);
        }, 5000);
    });
}

/**
 * Renders data visualization charts in the officer dashboard panel.
 */
function initOfficerDashboardCharts() {
    const canvas = document.getElementById('categoryChart');
    if (!canvas) return; // Only run on pages containing the chart canvas

    // Retrieve label and count details from HTML data elements
    const labels = JSON.parse(canvas.getAttribute('data-labels') || '[]');
    const data = JSON.parse(canvas.getAttribute('data-counts') || '[]');

    if (labels.length === 0) {
        // Fallback placeholder text if there are no items
        const ctx = canvas.getContext('2d');
        ctx.font = '14px Inter';
        ctx.fillStyle = '#64748b';
        ctx.textAlign = 'center';
        ctx.fillText('No grievance data available for charting.', canvas.width / 2, canvas.height / 2);
        return;
    }

    // Check if Chart.js is loaded
    if (typeof Chart === 'undefined') {
        console.warn('Chart.js library is not loaded.');
        return;
    }

    // Render Pie/Doughnut Chart
    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    '#ff9933', // Saffron
                    '#0f2042', // Ashoka Blue
                    '#1b853a', // Green
                    '#0284c7', // Sky Blue
                    '#8b5cf6', // Violet
                    '#f43f5e', // Rose
                    '#64748b'  // Slate
                ],
                borderWidth: 1,
                borderColor: '#ffffff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        boxWidth: 12,
                        font: {
                            family: 'Inter',
                            size: 11
                        }
                    }
                }
            },
            cutout: '65%'
        }
    });
}
