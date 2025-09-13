/* ---------------------------------------------------- */
/* 1. Navigation & Menus                      */
/* ---------------------------------------------------- */
document.addEventListener('DOMContentLoaded', () => {
    const hamburger = document.getElementById('hamburger-menu');
    const navMenu = document.getElementById('main-nav');

    // Toggle mobile menu visibility
    if (hamburger && navMenu) {
        hamburger.addEventListener('click', () => {
            navMenu.classList.toggle('hidden');
        });
    }

    // Smooth scroll to sections (requires anchor links in HTML)
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            document.querySelector(this.getAttribute('href')).scrollIntoView({
                behavior: 'smooth'
            });
        });
    });
});

/* ---------------------------------------------------- */
/* 2. Forms & Validation                      */
/* ---------------------------------------------------- */
function validateForm(form) {
    let isValid = true;
    const requiredInputs = form.querySelectorAll('[required]');

    requiredInputs.forEach(input => {
        if (!input.value.trim()) {
            isValid = false;
            // Example of showing an error message
            const errorMessage = input.nextElementSibling;
            if (errorMessage && errorMessage.classList.contains('error-message')) {
                errorMessage.style.display = 'block';
            } else {
                const newError = document.createElement('p');
                newError.classList.add('error-message', 'text-sm', 'text-red-500', 'mt-1');
                newError.textContent = `${input.previousElementSibling.textContent} is required.`;
                input.parentNode.insertBefore(newError, input.nextElementSibling);
            }
        } else {
            const errorMessage = input.nextElementSibling;
            if (errorMessage && errorMessage.classList.contains('error-message')) {
                errorMessage.style.display = 'none';
            }
        }
    });

    return isValid;
}

// Example usage on a form submission
// document.getElementById('your-form-id').addEventListener('submit', function(e) {
//     if (!validateForm(this)) {
//         e.preventDefault();
//     }
// });


/* ---------------------------------------------------- */
/* 3. Animations & Effects                    */
/* ---------------------------------------------------- */
const animateOnScroll = () => {
    const elements = document.querySelectorAll('.animate-on-scroll');
    elements.forEach(el => {
        if (el.getBoundingClientRect().top < window.innerHeight - 100) {
            el.classList.add('animate-fade-in');
        }
    });
};
window.addEventListener('scroll', animateOnScroll);
window.addEventListener('load', animateOnScroll);

// Placeholder for carousel/slider functionality
// function setupCarousel(selector) {
//     const carousel = document.querySelector(selector);
//     if (!carousel) return;
//     let currentIndex = 0;
//     const slides = carousel.querySelectorAll('.slide');
//     const totalSlides = slides.length;
//     // Logic to handle next/prev buttons and slide visibility
// }


/* ---------------------------------------------------- */
/* 4. Modals & Popups                         */
/* ---------------------------------------------------- */
// Placeholder for modal functionality
// function openModal(modalId) {
//     const modal = document.getElementById(modalId);
//     if (modal) modal.classList.remove('hidden');
// }
// function closeModal(modalId) {
//     const modal = document.getElementById(modalId);
//     if (modal) modal.classList.add('hidden');
// }


/* ---------------------------------------------------- */
/* 5. Dynamic Content                         */
/* ---------------------------------------------------- */
// Placeholder for tabbed content
// function setupTabs(containerSelector) {
//     const container = document.querySelector(containerSelector);
//     if (!container) return;
//     const tabs = container.querySelectorAll('.tab');
//     const panels = container.querySelectorAll('.tab-panel');
//     tabs.forEach(tab => {
//         tab.addEventListener('click', () => {
//             const targetPanel = document.getElementById(tab.dataset.target);
//             panels.forEach(panel => panel.classList.add('hidden'));
//             targetPanel.classList.remove('hidden');
//         });
//     });
// }


/* ---------------------------------------------------- */
/* 6. User Experience Enhancements            */
/* ---------------------------------------------------- */
const darkModeToggle = document.getElementById('dark-mode-toggle');
if (darkModeToggle) {
    darkModeToggle.addEventListener('click', () => {
        document.body.classList.toggle('dark-mode');
        // Save preference to localStorage
        if (document.body.classList.contains('dark-mode')) {
            localStorage.setItem('theme', 'dark');
        } else {
            localStorage.setItem('theme', 'light');
        }
    });
    // Load saved preference on page load
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme === 'dark') {
        document.body.classList.add('dark-mode');
    }
}

// Back-to-top button functionality
const backToTopBtn = document.getElementById('back-to-top-btn');
if (backToTopBtn) {
    window.addEventListener('scroll', () => {
        if (window.scrollY > 300) {
            backToTopBtn.classList.remove('hidden');
        } else {
            backToTopBtn.classList.add('hidden');
        }
    });
    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });
}


/* ---------------------------------------------------- */
/* 7. Data & API Integration                  */
/* ---------------------------------------------------- */
// Placeholder for fetching data from an API
// async function fetchData(url) {
//     try {
//         const response = await fetch(url);
//         if (!response.ok) throw new Error('Network response was not ok');
//         const data = await response.json();
//         return data;
//     } catch (error) {
//         console.error('Fetch error:', error);
//         return null;
//     }
// }
