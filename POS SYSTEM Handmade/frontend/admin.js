let allCategories = []; // Global variable to store categories

window.addEventListener('DOMContentLoaded', () => {
    console.log("Admin panel loaded.");
    
    // --- 1. Wire up report filter buttons ---
    document.getElementById('btn-daily').onclick = () => fetchReports('daily');
    document.getElementById('btn-weekly').onclick = () => fetchReports('weekly');
    document.getElementById('btn-monthly').onclick = () => fetchReports('monthly');
    document.getElementById('btn-all-time').onclick = () => fetchReports('all_time');
    
    // --- 2. Load all data on page load ---
    fetchReports('all_time'); 
    fetchAndRenderProducts(); // Load the product grid
    fetchAndRenderCategories(); // Load categories and fill dropdowns

    // --- 3. Wire up the "Add Product" form ---
    const addProductForm = document.getElementById('add-product-form');
    addProductForm.addEventListener('submit', async (event) => {
        event.preventDefault(); 
        
        // 1. Get all the values
        const name = document.getElementById('product-name').value;
        const price = document.getElementById('product-price').value;
        const categoryId = document.getElementById('product-category').value; // Get category
        const imageInput = document.getElementById('product-image');
        
        // 2. Package into FormData
        const formData = new FormData();
        formData.append('name', name);
        formData.append('price', parseFloat(price));
        formData.append('category_id', categoryId); // Add category
        
        if (imageInput.files.length > 0) {
            formData.append('product-image', imageInput.files[0]);
        }

        console.log(`Submitting new product with category ID: ${categoryId}`);
        
        // 3. Send the request
        const response = await fetch('/products', {
            method: 'POST',
            body: formData 
        });
        
        if (response.ok) {
            alert(`Product "${name}" added successfully!`);
            addProductForm.reset(); 
            fetchAndRenderProducts();
        } else {
            alert("Error: Failed to add product. (Did you select a category?)");
        }
    });

    // --- 4. Wire up the "Edit Product" Modal ---
    const editModal = document.getElementById('edit-modal');
    const cancelBtn = document.getElementById('modal-btn-cancel');
    const editForm = document.getElementById('edit-product-form');

    // Make the "Cancel" button close the modal
    cancelBtn.onclick = () => {
        editModal.style.display = 'none';
    };

    // Make the "Save Changes" (submit) button work
    editForm.addEventListener('submit', async (event) => {
        event.preventDefault(); 
        
        // 1. Get all the data from the form
        const productId = document.getElementById('edit-product-id').value;
        const name = document.getElementById('edit-product-name').value;
        const price = document.getElementById('edit-product-price').value;
        const categoryId = document.getElementById('edit-product-category').value; // Get category
        const imageInput = document.getElementById('edit-product-image');

        // 2. Package it up in FormData
        const formData = new FormData();
        formData.append('name', name);
        formData.append('price', parseFloat(price));
        formData.append('category_id', categoryId); // Add category
        
        if (imageInput.files.length > 0) {
            formData.append('product-image', imageInput.files[0]);
        }
        
        console.log(`Submitting update for product ID: ${productId} with category ID: ${categoryId}`);
        
        // 3. Send it to our new POST /products/<id> API
        const response = await fetch(`/products/${productId}`, {
            method: 'POST',
            body: formData 
        });
        
        // 4. Give feedback and refresh
        if (response.ok) {
            alert("Product updated successfully!");
            editModal.style.display = 'none'; 
            fetchAndRenderProducts(); 
        } else {
            alert("Error: Failed to update product. (Did you select a category?)");
        }
    });

    // --- 5. Wire up the "Add Category" form ---
    const categoryForm = document.getElementById('add-category-form');
    categoryForm.addEventListener('submit', async (event) => {
        event.preventDefault();
        
        const nameInput = document.getElementById('category-name');
        const name = nameInput.value;
        
        if (!name) return;
        
        const response = await fetch('/categories', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name: name })
        });
        
        if (response.ok) {
            alert("Category added!");
            nameInput.value = ""; // Clear the form
            fetchAndRenderCategories(); // Refresh the list AND dropdowns
        } else {
            alert("Error: This category name might already exist.");
        }
    });

}); // --- END OF DOMContentLoaded ---

// ------------------------------------
// --- ALL FUNCTIONS ARE BELOW HERE ---
// ------------------------------------

// --- REPORTING FUNCTIONS ---

async function fetchReports(period) {
    console.log(`Fetching reports for: ${period}`);
    await fetchCashInflow(period);
    await fetchBestSellers(period);
}

async function fetchCashInflow(period) {
    const response = await fetch(`/reports/cash-inflow?period=${period}`);
    const data = await response.json();
    const display = document.getElementById('cash-inflow-display');
    display.innerText = `₱${data.total_inflow.toFixed(2)}`;
}

async function fetchBestSellers(period) {
    const response = await fetch(`/reports/best-sellers?period=${period}`);
    const data = await response.json();
    const list = document.getElementById('best-sellers-list');
    list.innerHTML = "";
    
    if (data.length === 0) {
        list.innerHTML = "<li>No sales data for this period.</li>";
        return;
    }
    
    data.forEach(item => {
        const li = document.createElement('li');
        li.innerText = `${item.name} — ${item.total_sold} sold`;
        list.appendChild(li);
    });
}

// --- PRODUCT MANAGEMENT FUNCTIONS ---

async function fetchAndRenderProducts() {
    console.log("Fetching current product list...");
    
    const response = await fetch('/api/products-admin');
    const products = await response.json();
    
    const list = document.getElementById('current-product-list');
    list.innerHTML = ""; 
    
    if (products.length === 0) {
        list.innerHTML = "<p>No products in the menu yet.</p>";
        return;
    }
    
    products.forEach(product => {
        const card = document.createElement('div');
        card.className = 'product-card admin-product-card';
        
        // 1. The Delete Button
        const deleteButton = document.createElement('button');
        deleteButton.className = 'admin-delete-btn';
        deleteButton.innerText = "X";
        deleteButton.onclick = async (e) => {
            e.stopPropagation();
            if (confirm(`Are you sure you want to delete "${product.name}"?`)) {
                const deleteResponse = await fetch(`/products/${product.id}`, {
                    method: 'DELETE'
                });
                
                if (deleteResponse.ok) {
                    alert("Product deleted.");
                    fetchAndRenderProducts();
                    fetchReports('all_time');
                } else {
                    alert("Error: Failed to delete product.");
                }
            }
        };

        // 2. The Edit Button
        const editButton = document.createElement('button');
        editButton.className = 'admin-edit-btn';
        editButton.innerText = "Edit";
        editButton.onclick = (e) => {
            e.stopPropagation();
            openEditModal(product); // Call our function to open the modal
        };

        // 3. Image Wrapper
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
        
        // 4. Info Div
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
        
        // 5. Assemble the card
        card.appendChild(deleteButton);
        card.appendChild(editButton);
        card.appendChild(imgWrapper);
        card.appendChild(info);
        
        list.appendChild(card);
    });
}

function openEditModal(product) {
    console.log("Opening edit modal for:", product.name);
    
    // 1. Find all the modal's form fields
    const editModal = document.getElementById('edit-modal');
    const idInput = document.getElementById('edit-product-id');
    const nameInput = document.getElementById('edit-product-name');
    const priceInput = document.getElementById('edit-product-price');
    const categorySelect = document.getElementById('edit-product-category'); // Find select
    const imageInput = document.getElementById('edit-product-image');
    const imagePreview = document.getElementById('edit-current-image-wrapper');
    
    // 2. Pre-fill the form with the product's data
    idInput.value = product.id;
    nameInput.value = product.name;
    priceInput.value = product.price.toFixed(2);
    
    // 3. Pre-select the correct category
    categorySelect.value = product.category_id || ""; // Set the dropdown's value
    
    // 4. Show the current image
    imagePreview.innerHTML = "";
    if (product.image_filename) {
        imagePreview.innerHTML = `
            <p>Current Image:</p>
            <img src="/uploads/${product.image_filename}" alt="Current Image">
        `;
    } else {
        imagePreview.innerHTML = "<p>No current image.</p>";
    }
    
    // 5. Clear the file input
    imageInput.value = "";
    
    // 6. Show the modal!
    editModal.style.display = 'flex';
}

// --- CATEGORY FUNCTIONS ---

async function fetchAndRenderCategories() {
    console.log("Fetching categories...");
    const list = document.getElementById('category-list');
    list.innerHTML = "<li>Loading...</li>";
    
    const response = await fetch('/categories');
    const categories = await response.json();
    
    allCategories = categories; // Save to global variable
    populateCategoryDropdowns(); // Fill the dropdowns
    
    list.innerHTML = ""; // Clear list
    
    if (categories.length === 0) {
        list.innerHTML = "<li>No categories yet.</li>";
        return;
    }
    
    categories.forEach(category => {
        const li = document.createElement('li');
        
        const nameSpan = document.createElement('span');
        nameSpan.innerText = category.name;
        
        const deleteBtn = document.createElement('button');
        deleteBtn.innerText = "Delete";
        deleteBtn.onclick = () => deleteCategory(category.id, category.name);
        
        li.appendChild(nameSpan);
        li.appendChild(deleteBtn);
        list.appendChild(li);
    });
}

async function deleteCategory(id, name) {
    if (!confirm(`Are you sure you want to delete the category "${name}"?`)) {
        return;
    }
    
    const response = await fetch(`/categories/${id}`, {
        method: 'DELETE'
    });
    
    if (response.ok) {
        alert("Category deleted.");
        fetchAndRenderCategories(); // Refresh the list AND dropdowns
    } else {
        alert("Error: Failed to delete category. (Maybe it's still in use?)");
    }
}

function populateCategoryDropdowns() {
    console.log("Populating category dropdowns...");
    
    const addSelect = document.getElementById('product-category');
    const editSelect = document.getElementById('edit-product-category');

    // Clear old options (but keep the first "Select..." option)
    addSelect.innerHTML = '<option value="">-- Select a category --</option>';
    editSelect.innerHTML = '<option value="">-- Select a category --</option>';
    
    // Add each category as a new <option>
    allCategories.forEach(category => {
        const option = document.createElement('option');
        option.value = category.id;
        option.innerText = category.name;
        
        // Add to both dropdowns
        addSelect.appendChild(option.cloneNode(true));
        editSelect.appendChild(option.cloneNode(true));
    });
}