// Policy Page JavaScript
document.addEventListener('DOMContentLoaded', function() {
    console.log('%c📄 Policy Page Loaded', 'color: #3498db; font-size: 14px; font-weight: bold;');
    
    // Create scroll to top button
    const scrollTopBtn = document.createElement('button');
    scrollTopBtn.className = 'scroll-top-btn';
    scrollTopBtn.innerHTML = '<i class="fas fa-chevron-up"></i>';
    scrollTopBtn.title = 'Scroll to top';
    document.body.appendChild(scrollTopBtn);
    
    // Smooth scroll for anchor links within page
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            const href = this.getAttribute('href');
            
            if (href !== '#') {
                e.preventDefault();
                
                const targetId = href.substring(1);
                const targetElement = document.getElementById(targetId);
                
                if (targetElement) {
                    // Update active TOC link
                    updateActiveTocLink(targetId);
                    
                    // Smooth scroll
                    window.scrollTo({
                        top: targetElement.offsetTop - 100,
                        behavior: 'smooth'
                    });
                    
                    // Update URL hash without jumping
                    history.pushState(null, null, href);
                }
            }
        });
    });
    
    // Update active TOC link based on scroll position
    function updateActiveTocLink(activeId) {
        document.querySelectorAll('.toc-link').forEach(link => {
            link.classList.remove('active');
            
            const linkHref = link.getAttribute('href');
            if (linkHref === `#${activeId}`) {
                link.classList.add('active');
            }
        });
    }
    
    // Intersection Observer for active section detection
    const observerOptions = {
        threshold: 0.2,
        rootMargin: '-100px 0px -50% 0px'
    };
    
    const sectionObserver = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const sectionId = entry.target.id;
                updateActiveTocLink(sectionId);
            }
        });
    }, observerOptions);
    
    // Observe all policy sections
    document.querySelectorAll('.policy-section').forEach(section => {
        sectionObserver.observe(section);
    });
    
    // Scroll to top functionality
    window.addEventListener('scroll', function() {
        if (window.scrollY > 500) {
            scrollTopBtn.style.display = 'flex';
        } else {
            scrollTopBtn.style.display = 'none';
        }
    });
    
    scrollTopBtn.addEventListener('click', function() {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
    
    // Print policy functionality
    const printBtn = document.createElement('button');
    printBtn.className = 'print-btn';
    printBtn.innerHTML = '<i class="fas fa-print"></i> Print Policies';
    printBtn.style.cssText = `
        position: fixed;
        bottom: 30px;
        left: 30px;
        background: #2c3e50;
        color: white;
        border: none;
        padding: 12px 20px;
        border-radius: 8px;
        cursor: pointer;
        display: flex;
        align-items: center;
        gap: 8px;
        font-weight: 500;
        z-index: 1000;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: all 0.3s;
    `;
    
    printBtn.addEventListener('mouseenter', function() {
        this.style.transform = 'translateY(-2px)';
        this.style.boxShadow = '0 6px 20px rgba(0,0,0,0.15)';
    });
    
    printBtn.addEventListener('mouseleave', function() {
        this.style.transform = 'translateY(0)';
        this.style.boxShadow = '0 4px 15px rgba(0,0,0,0.1)';
    });
    
    printBtn.addEventListener('click', function() {
        window.print();
    });
    
    document.body.appendChild(printBtn);
    
    // Print styles
    const printStyles = document.createElement('style');
    printStyles.textContent = `
        @media print {
            .navbar, .footer, .mobile-menu, .scroll-top-btn, .print-btn,
            .toc-container, .policy-footer {
                display: none !important;
            }
            
            .policy-header {
                background: white !important;
                color: black !important;
                padding: 20px 0 !important;
            }
            
            .policy-section {
                box-shadow: none !important;
                border: 1px solid #ddd !important;
                page-break-inside: avoid;
            }
            
            body {
                font-size: 12pt;
                line-height: 1.5;
            }
            
            h1, h2, h3 {
                color: black !important;
            }
            
            a {
                color: black !important;
                text-decoration: none !important;
            }
            
            .policy-card {
                background: white !important;
                border: 1px solid #eee !important;
            }
        }
    `;
    document.head.appendChild(printStyles);
    
    // Expand/Collapse functionality for mobile
    if (window.innerWidth <= 768) {
        const sectionHeaders = document.querySelectorAll('.section-header');
        
        sectionHeaders.forEach(header => {
            const toggleBtn = document.createElement('button');
            toggleBtn.className = 'section-toggle';
            toggleBtn.innerHTML = '<i class="fas fa-chevron-down"></i>';
            toggleBtn.style.cssText = `
                margin-left: auto;
                background: none;
                border: none;
                font-size: 1.2rem;
                color: #3498db;
                cursor: pointer;
                transition: transform 0.3s;
            `;
            
            const sectionContent = header.nextElementSibling;
            let isExpanded = true;
            
            toggleBtn.addEventListener('click', function() {
                isExpanded = !isExpanded;
                
                if (isExpanded) {
                    sectionContent.style.display = 'block';
                    this.innerHTML = '<i class="fas fa-chevron-down"></i>';
                    this.style.transform = 'rotate(0deg)';
                } else {
                    sectionContent.style.display = 'none';
                    this.innerHTML = '<i class="fas fa-chevron-right"></i>';
                    this.style.transform = 'rotate(-90deg)';
                }
            });
            
            header.appendChild(toggleBtn);
        });
    }
    
    // Last updated date (dynamic)
    const currentDate = new Date();
    const formattedDate = currentDate.toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'long',
        year: 'numeric'
    });
    
    document.querySelectorAll('.last-updated, .last-updated-footer').forEach(el => {
        el.innerHTML = el.innerHTML.replace('January 1, 2024', formattedDate);
    });
    
    // Add copy email functionality
    document.querySelectorAll('a[href^="mailto:"]').forEach(emailLink => {
        emailLink.style.cursor = 'pointer';
        emailLink.title = 'Click to copy email address';
        
        emailLink.addEventListener('click', function(e) {
            e.preventDefault();
            const email = this.href.replace('mailto:', '');
            
            navigator.clipboard.writeText(email).then(() => {
                // Show notification
                const notification = document.createElement('div');
                notification.textContent = `Copied: ${email}`;
                notification.style.cssText = `
                    position: fixed;
                    top: 20px;
                    right: 20px;
                    background: #27ae60;
                    color: white;
                    padding: 10px 20px;
                    border-radius: 8px;
                    z-index: 1000;
                    animation: slideIn 0.3s ease;
                `;
                
                document.body.appendChild(notification);
                
                setTimeout(() => {
                    notification.style.animation = 'slideOut 0.3s ease';
                    setTimeout(() => {
                        notification.remove();
                    }, 300);
                }, 2000);
            });
            
            // Still allow normal click after a delay
            setTimeout(() => {
                window.location.href = `mailto:${email}`;
            }, 100);
        });
    });
    
    // Add animation styles
    const animationStyles = document.createElement('style');
    animationStyles.textContent = `
        @keyframes slideIn {
            from {
                transform: translateX(100%);
                opacity: 0;
            }
            to {
                transform: translateX(0);
                opacity: 1;
            }
        }
        
        @keyframes slideOut {
            from {
                transform: translateX(0);
                opacity: 1;
            }
            to {
                transform: translateX(100%);
                opacity: 0;
            }
        }
        
        .policy-card {
            animation: fadeInUp 0.5s ease;
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
    `;
    document.head.appendChild(animationStyles);
    
    // Console info
    console.log('Policy page interactive features loaded.');
    console.log('Features: Smooth scrolling, active section tracking, print functionality.');
});