// Navigation functionality
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const mainContent = document.getElementById('mainContent');
    const toggleBtn = document.getElementById('toggleSidebar');
    
    sidebar.classList.toggle('collapsed');
    mainContent.classList.toggle('expanded');
    
    // Update button icon and position
    const icon = toggleBtn.querySelector('i');
    if (sidebar.classList.contains('collapsed')) {
        icon.className = 'fas fa-arrow-right';
        toggleBtn.style.left = '270px'; // Move to right of sidebar when closed
    } else {
        icon.className = 'fas fa-arrow-left';
        toggleBtn.style.left = '10px'; // Move to extreme left when open
    }
}

// Set active navigation item based on current page
function setActiveNavItem() {
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll('.nav-item');
    const sidebar = document.getElementById('sidebar');
    const toggleBtn = document.getElementById('toggleSidebar');
    
    navItems.forEach(item => {
        item.classList.remove('active');
        const href = item.getAttribute('href');
        
        if (href === currentPath || 
            (currentPath === '/' && href === '/') ||
            (currentPath.includes('/equipment-list') && href === '/equipment-list') ||
            (currentPath.includes('/predictive-analytics') && href === '/predictive-analytics')) {
            item.classList.add('active');
        }
    });
    
    // Ensure toggle button position is correct based on sidebar state
    if (sidebar && toggleBtn) {
        if (sidebar.classList.contains('collapsed')) {
            toggleBtn.style.left = '270px'; // Move to right of sidebar when closed
            const icon = toggleBtn.querySelector('i');
            if (icon) icon.className = 'fas fa-arrow-right';
        } else {
            toggleBtn.style.left = '10px'; // Move to extreme left when open
            const icon = toggleBtn.querySelector('i');
            if (icon) icon.className = 'fas fa-arrow-left';
        }
    }
}

// Initialize navigation when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    setActiveNavItem();
});

// Notification system
function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = `notification ${type} show`;
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}
