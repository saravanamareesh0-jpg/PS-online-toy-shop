

// Add products to cart

function addToCart(name, price) {
    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    cart.push({ name: name, price: price });

    localStorage.setItem("cart", JSON.stringify(cart));

    let message = 
        "🧸 PS TOY SHOP - New Order\n\n" +
        "Product: " + name + "\n" +
        "Price: ₹" + price + "\n\n" +
        "Please confirm this order.";

    let phone1 = "918668030910";
    let phone2 = "917868906736";

    alert(name + " Added to Cart Successfully!");

    let whatsappURL1 =
        "https://wa.me/" + phone1 + "?text=" + encodeURIComponent(message);

    let whatsappURL2 =
        "https://wa.me/" + phone2 + "?text=" + encodeURIComponent(message);

    window.open(whatsappURL1, "_blank");
    window.open(whatsappURL2, "_blank");
}

// Display cart
function displayCart() {
    let cart = JSON.parse(localStorage.getItem("cart")) || [];
    let cartItems = document.getElementById("cart-items");
    let totalElement = document.getElementById("total");

    if (!cartItems || !totalElement) return;

    cartItems.innerHTML = "";
    let total = 0;

    cart.forEach(function(item) {
        cartItems.innerHTML +=
            "<p>" + item.name + " - ₹" + item.price + "</p>";
        total += Number(item.price);
    });

    totalElement.innerHTML = "Total Amount: ₹" + total;
}

// Clear cart
function clearCart() {
    localStorage.removeItem("cart");
    displayCart();
    alert("Cart Cleared!");
}

// Guest Order
async function placeOrder(event) {
    event.preventDefault();

    let name = document.getElementById("customer-name").value;
    let phone = document.getElementById("customer-phone").value;
    let cart = JSON.parse(localStorage.getItem("cart")) || [];

    if (cart.length === 0) {
        alert("Your cart is empty!");
        return;
    }

    try {
        let response = await fetch("/place_order", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, phone, cart })
        });

        let result = await response.json();

        if (response.ok) {
            alert(result.message);
            localStorage.removeItem("cart");
            displayCart();
            document.getElementById("order-form").reset();
        } else {
            alert(result.message);
        }
    } catch (error) {
        alert("Server connection error!");
    }
}

// User Registration
async function registerUser(event) {
    event.preventDefault();

    let name = document.getElementById("reg-name").value;
    let email = document.getElementById("reg-email").value;
    let password = document.getElementById("reg-password").value;

    try {
        let response = await fetch("/register", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ name, email, password })
        });

        let result = await response.json();
        alert(result.message);

        if (response.ok) {
            document.getElementById("register-form").reset();
        }
    } catch (error) {
        alert("Server connection error!");
    }
}

// User Login
async function loginUser(event) {
    event.preventDefault();

    let email = document.getElementById("login-email").value;
    let password = document.getElementById("login-password").value;

    try {
        let response = await fetch("/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        let result = await response.json();
        alert(result.message);

        if (response.ok) {
            window.location.href = "/";
        }
    } catch (error) {
        alert("Server connection error!");
    }
}

// Feedback demo
function sendFeedback(event) {
    event.preventDefault();
    alert("Thank you for your feedback!");
}

// Connect forms
document.addEventListener("DOMContentLoaded", function() {
    displayCart();

    let orderForm = document.getElementById("order-form");
    if (orderForm) {
        orderForm.addEventListener("submit", placeOrder);
    }

    let registerForm = document.getElementById("register-form");
    if (registerForm) {
        registerForm.addEventListener("submit", registerUser);
    }

    let loginForm = document.getElementById("login-form");
    if (loginForm) {
        loginForm.addEventListener("submit", loginUser);
    }
    let feedbackForm = document.getElementById("feedback-form");

if (feedbackForm) {
    feedbackForm.addEventListener("submit", submitFeedback);
}
});
// Customer Feedback
async function submitFeedback(event) {
    event.preventDefault();

    let name = document.getElementById("feedback-name").value;
    let email = document.getElementById("feedback-email").value;
    let message = document.getElementById("feedback-message").value;

    try {
        let response = await fetch("/submit_feedback", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, message })
        });

        let result = await response.json();
        alert(result.message);

        if (response.ok) {
            document.getElementById("feedback-form").reset();
        }

    } catch (error) {
        alert("Server connection error!");
    }
}