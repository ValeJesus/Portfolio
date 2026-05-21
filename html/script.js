const navLinks = document.querySelectorAll('.menu a');
navLinks.forEach(link => {
  link.addEventListener('click', event => {
    const target = document.querySelector(link.getAttribute('href'));
    if (target) {
      event.preventDefault();
      target.scrollIntoView({ behavior: 'smooth' });
    }
  });
});

const contactForm = document.querySelector('#contact-form');
const contactButton = document.querySelector('#contact-button');

if (contactForm) {
  contactForm.addEventListener('submit', async event => {
    event.preventDefault();

    const formData = {
      name: contactForm.name.value,
      email: contactForm.email.value,
      message: contactForm.message.value,
    };

    contactButton.disabled = true;
    contactButton.textContent = 'Enviando...';

    try {
      const response = await fetch('/api/contact', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData),
      });

      const result = await response.json();
      if (!response.ok) {
        throw new Error(result.message || 'Erro ao enviar mensagem.');
      }

      alert(result.message);
      contactForm.reset();
    } catch (error) {
      alert(error.message);
    } finally {
      contactButton.disabled = false;
      contactButton.textContent = 'Enviar mensagem';
    }
  });
}
