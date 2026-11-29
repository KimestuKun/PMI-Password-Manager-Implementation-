const generate = document.getElementById('generate');
generate?.addEventListener('click', () => {
    // 64 distinct symbols. A six-bit index selects each with equal probability.
    const alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
    const bytes = crypto.getRandomValues(new Uint8Array(20));
    document.getElementById('password').value = Array.from(bytes, b => alphabet[b & 63]).join('');
});
// Also clear the displayed dashboard after inactivity in this browser tab.
if (document.querySelector('input[value="lock"]')) {
    // Server expiry is measured from the last request, even while typing.
    setTimeout(() => location.replace('/'), 301000);
}
window.addEventListener('pageshow', event => { if (event.persisted) location.replace('/'); });
