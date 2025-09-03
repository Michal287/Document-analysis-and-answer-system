document.addEventListener("DOMContentLoaded", function () {
    const sidebarToggle = document.querySelector('.js-sidebar-toggle');
    const mainContainer = document.querySelector('.main-container');

    if (sidebarToggle && mainContainer) {
        sidebarToggle.addEventListener('click', function () {
            mainContainer.classList.toggle('sidebar-hidden');
        });
    } else {
        console.error('Nie znaleziono elementu .js-sidebar-toggle lub .main-container');
    }
});

document.addEventListener('DOMContentLoaded', function () {
    const tasksLink = document.querySelector('[href="#tasksMenu"]');
    const tasksIcon = document.querySelector('#tasksIcon');

    tasksLink.addEventListener('click', function () {
        tasksIcon.classList.toggle('fa-chevron-down');
        tasksIcon.classList.toggle('fa-chevron-left');
    });
});

document.addEventListener("DOMContentLoaded", function () {
    initAboutDropdown();
});

function initAboutDropdown() {
    const aboutDropdown = document.querySelector('#aboutDropdown');
    const aboutIcon = document.querySelector('#aboutIcon');

    if (aboutDropdown && aboutIcon) {
        aboutDropdown.addEventListener('click', function () {
            if (aboutDropdown.getAttribute('aria-expanded') === 'true') {
                aboutIcon.style.transform = 'rotate(0deg)';
            } else {
                aboutIcon.style.transform = 'rotate(180deg)';
            }
        });
    } else {
        console.error('Nie znaleziono elementu #aboutDropdown lub #aboutIcon');
    }
}

document.addEventListener("DOMContentLoaded", function () {
    const settingsButton = document.getElementById("settingsButton");
    const settingsSidebar = new bootstrap.Offcanvas(document.getElementById("settingsSidebar"));

    if (settingsButton) {
        settingsButton.addEventListener("click", function () {
            settingsSidebar.show();
        });
    }
});
