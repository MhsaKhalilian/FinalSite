document.addEventListener('DOMContentLoaded', function() {

    const stars = document.querySelectorAll('.star');
    
    stars.forEach(star => {
        star.addEventListener('click', function() {
            const score = this.dataset.score;
            const comicId = this.closest('.stars').dataset.comicId;
            
         
            this.style.opacity = '0.7';
            
            fetch(`/comics/${comicId}/rate/`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-CSRFToken': getCookie('csrftoken')
                },
                body: `score=${score}`
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json();
            })
            .then(data => {
                if (data.success) {
                
                    showMessage('امتیاز شما با موفقیت ثبت شد!', 'success');
                    
                   
                    setTimeout(() => {
                        location.reload();
                    }, 1000);
                } else {
                    showMessage('خطا در ثبت امتیاز!', 'error');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showMessage('خطا در ارتباط با سرور!', 'error');
            })
            .finally(() => {
         
                this.style.opacity = '1';
            });
        });
    });
    
 
    stars.forEach(star => {
        star.addEventListener('mouseover', function() {
            const score = this.dataset.score;
            highlightStars(score);
        });
        
        star.addEventListener('mouseout', function() {
            resetStars();
        });
    });
    
 
    function highlightStars(score) {
        stars.forEach(star => {
            if (star.dataset.score <= score) {
                star.style.color = '#ffc107';
            } else {
                star.style.color = '#ddd';
            }
        });
    }
    
 
    function resetStars() {
        stars.forEach(star => {
            if (star.classList.contains('active')) {
                star.style.color = '#ffc107';
            } else {
                star.style.color = '#ddd';
            }
        });
    }
    
   
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    

    function showMessage(message, type) {

        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        messageDiv.style.cssText = `
            position: fixed;
            top: 100px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-family: var(--font-matn);
            z-index: 10000;
            max-width: 300px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            animation: slideIn 0.3s ease;
        `;
        
        if (type === 'success') {
            messageDiv.style.background = '#28a745';
        } else if (type === 'error') {
            messageDiv.style.background = '#dc3545';
        }
        
        messageDiv.textContent = message;
        
   
        document.body.appendChild(messageDiv);
      
        setTimeout(() => {
            messageDiv.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => {
                if (messageDiv.parentNode) {
                    messageDiv.parentNode.removeChild(messageDiv);
                }
            }, 300);
        }, 3000);
    }
    
   
    const style = document.createElement('style');
    style.textContent = `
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
    `;
    document.head.appendChild(style);
  
    const purchaseButtons = document.querySelectorAll('.read-button.locked');
    purchaseButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('آیا مایل به خرید این فصل هستید؟')) {
                e.preventDefault();
            }
        });
    });
});


function updateReadingProgress(chapterId, pageNumber) {
    fetch('/update-reading-progress/', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': getCookie('csrftoken')
        },
        body: `chapter_id=${chapterId}&page_number=${pageNumber}`
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            console.log('Reading progress updated');
        }
    })
    .catch(error => {
        console.error('Error updating reading progress:', error);
    });
}

const hamburger = document.getElementById('hamburger');
const navMenu = document.getElementById('navMenu');
const navOverlay = document.getElementById('navOverlay');

function toggleMenu() {
    hamburger.classList.toggle('active');
    navMenu.classList.toggle('active');
    navOverlay.classList.toggle('active');
    document.body.style.overflow = navMenu.classList.contains('active') ? 'hidden' : '';
}

hamburger.addEventListener('click', toggleMenu);
navOverlay.addEventListener('click', toggleMenu);

const navLinks = document.querySelectorAll('.nav-menu a');
navLinks.forEach(link => {
    link.addEventListener('click', () => {
        hamburger.classList.remove('active');
        navMenu.classList.remove('active');
        navOverlay.classList.remove('active');
        document.body.style.overflow = '';
    });
});

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && navMenu.classList.contains('active')) {
        toggleMenu();
    }
});

