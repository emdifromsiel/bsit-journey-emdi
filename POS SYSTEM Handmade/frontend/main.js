let cart = [];

window.addEventListener('DOMContentLoaded', () => {
    console.log("Cashier screen loaded. Fetching products...");
    fetchProducts(); //function to get products from backend

    const checkoutButton = document.getElementById('checkout-button');
    checkoutButton.onclick = () => submitOrder();
});

// --- THIS IS THE NEW, UPGRADED FUNCTION ---
async function fetchProducts() {
    // 1. Fetch the new grouped data
    const response = await fetch('/products');
    const productsByCategory = await response.json();
    console.log("Products received (grouped):", productsByCategory);
    
    // 2. Get the main list div
    const productListDiv = document.getElementById('product-list');
    productListDiv.innerHTML = ""; // Clear old content
    
    // 3. Loop over the *categories* (e.g., "Main Dishes", "Drinks")
    for (const categoryName in productsByCategory) {
        
        // 3.1 Create the <h2> header
        const header = document.createElement('h2');
        header.className = 'category-header';
        header.innerText = categoryName;
        productListDiv.appendChild(header);
        
        // 3.2 Create the grid for this category's products
        const grid = document.createElement('div');
        grid.className = 'category-grid';
        
        // 3.3 Get the list of products for this category
        const products = productsByCategory[categoryName];
        
        // 3.4 Loop over the *products* in this category
        products.forEach(product => {
            // This is the same card-building logic as before
            const card = document.createElement('div');
            card.className = 'product-card';
            card.onclick = () => addItemToCart(product);
            
            const imgWrapper = document.createElement('div');
            imgWrapper.className = 'product-image-wrapper';
            if (product.image_filename) {
                const img = document.createElement('img');
                img.src = `/uploads/${product.image_filename}`;
                img.alt = product.name;
                imgWrapper.appendChild(img);
            } else {
                imgWrapper.innerText = product.name;
                imgWrapper.classList.add('no-image');
            }
            
            const info = document.createElement('div');
            info.className = 'product-info';
            
            const name = document.createElement('span');
            name.className = 'product-name';
            name.innerText = product.name;
            
            const price = document.createElement('span');
            price.className = 'product-price';
            price.innerText = `₱${product.price.toFixed(2)}`;
            
            info.appendChild(name);
            info.appendChild(price);
            
            card.appendChild(imgWrapper);
            card.appendChild(info);
            
            // Add the card to this category's grid
            grid.appendChild(card);
        });
        
        // 3.5 Add the completed grid to the main list
        productListDiv.appendChild(grid);
    }
}

function addItemToCart(product) {
    console.log("Adding to cart:", product.name);
    let existingItem = cart.find(item => item.id === product.id);

    if (existingItem) {
        existingItem.quantity++;
    } else {
        cart.push({...product, quantity: 1});
    }
    renderCart();
}

function renderCart() {
    const cartListUL = document.getElementById('cart-list');
    const totalPriceH3 = document.getElementById('total-price');

    cartListUL.innerHTML = "";
    let total = 0;

    if (cart.length === 0) {
        cartListUL.innerHTML = "<li>Cart is empty</li>";
        totalPriceH3.innerText = "Total: ₱0.00";
        return;
    }

    cart.forEach(item => {
        const li = document.createElement('li');
        li.className = 'cart-item'; // Add a class for styling
        
        // --- THIS IS THE NEW PART ---
        
        // 1. Text for the item name and price
        const itemText = document.createElement('span');
        itemText.className = 'cart-item-name';
        itemText.innerText = `${item.name} - ₱${(item.price * item.quantity).toFixed(2)}`;
        
        // 2. The new controls div
        const controls = document.createElement('div');
        controls.className = 'cart-item-controls';
        
        // 3. The '-' button
        const minusBtn = document.createElement('button');
        minusBtn.className = 'cart-control-btn';
        minusBtn.innerText = "−"; // This is a minus sign, not a dash
        // This re-uses your existing function!
        minusBtn.onclick = () => removeItemFromCart(item.id); 
        
        // 4. The quantity display
        const quantityText = document.createElement('span');
        quantityText.className = 'cart-item-quantity';
        quantityText.innerText = item.quantity;
        
        // 5. The '+' button
        const plusBtn = document.createElement('button');
        plusBtn.className = 'cart-control-btn';
        plusBtn.innerText = "+";
        // This re-uses your existing function!
        plusBtn.onclick = () => addItemToCart(item); 
        
        //  [Controls Div: [-] [Qty] [+]] ]

        // 6. Assemble the controls
        controls.appendChild(minusBtn);
        controls.appendChild(quantityText);
        controls.appendChild(plusBtn);
        
        // 7. Assemble the <li>
        li.appendChild(itemText);
        li.appendChild(controls);
        
        cartListUL.appendChild(li);
        
        // --- END OF NEW PART ---
        
        total += (item.price * item.quantity);
    });
    totalPriceH3.innerText = `Total: ₱${total.toFixed(2)}`;
}

async function submitOrder() {
    if (cart.length === 0) {
        alert("Cannot submit an empty order!");
        return;
    }
    
    console.log("Submitting order...");

    let total = 0;
    cart.forEach(item => {
        total += (item.price * item.quantity);
    });

    const orderData = {
        items: cart,
        total: total
    };

    const response = await fetch('/create-order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(orderData)
    });

    if (response.ok) {
        const savedOrder = await response.json();
        console.log("Order saved: ", savedOrder);
        alert(`Order #${savedOrder.order_id} has been submitted!`);
        
        cart = [];
        renderCart();
    } else {
        alert("Error: Failed to submit order.");
    }
}

function removeItemFromCart(productID) {
    console.log("Removing item with ID:", productID);
    const itemIndex = cart.findIndex(item => item.id === productID);
    
    if (itemIndex > -1) {
        const item = cart[itemIndex];
        if (item.quantity > 1) {
            item.quantity--;
        } else {
            cart.splice(itemIndex, 1);
        }
    }
    renderCart();
}