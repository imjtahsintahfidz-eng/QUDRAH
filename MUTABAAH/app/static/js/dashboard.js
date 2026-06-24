function toggleMenu(event) {
    event.stopPropagation(); 
    const profileMenu = document.getElementById("profileMenu");
    if (profileMenu) {
        profileMenu.classList.toggle("show-menu");
    }
}

window.addEventListener('click', function(event) {
    if (!event.target.closest('.user-profile-minimal')) {
        const dropdowns = document.getElementsByClassName("profile-dropdown-up");
        for (let i = 0; i < dropdowns.length; i++) {
            let openDropdown = dropdowns[i];
            if (openDropdown.classList.contains('show-menu')) {
                openDropdown.classList.remove('show-menu');
            }
        }
    }
});