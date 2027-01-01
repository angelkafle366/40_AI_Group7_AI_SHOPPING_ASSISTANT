
document.addEventListener("DOMContentLoaded", function () {

    const API_URL = "/api/products/";

    async function readApiResponse(response) {
        const contentType = response.headers.get("content-type") || "";

        if (!contentType.toLowerCase().includes("application/json")) {
            throw new Error(
                "The server returned an unexpected response (HTTP " +
                response.status + ")."
            );
        }

        return response.json();
    }

    const productForm = document.getElementById("product-form");
    const formSection = document.getElementById("product-form-section");
    const formTitle = document.getElementById("form-title");
    const tableBody = document.getElementById("product-table-body");

    const addButton = document.getElementById("add-product-btn");
    const cancelButton = document.getElementById("cancel-btn");
    const emptyMessage = document.getElementById("empty-message");

    // PRODUCT FEATURES POPUP
    const featuresModal = document.getElementById("features-modal");
    const featuresProductName = document.getElementById("features-product-name");
    const featuresList = document.getElementById("features-list");
    const closeFeaturesButton = document.getElementById("close-features-btn");
    let lastFeaturesTrigger = null;

    // FORM INPUTS
    const productId = document.getElementById("product-id");
    const productName = document.getElementById("product-name");
    const productCategory = document.getElementById("product-category");
    const productPrice = document.getElementById("product-price");
    const productStock = document.getElementById("product-stock");
    const productDescription = document.getElementById("product-description");
    const productFeatures = document.getElementById("product-features");

    // HIDE FORM INITIALLY
    formSection.style.display = "none";
    emptyMessage.hidden = false;


    // LOAD PRODUCTS
    async function loadProducts() {

        try {
            const response = await fetch(API_URL);

            if (!response.ok) {
                throw new Error("Unable to load products");
            }

            const products = await readApiResponse(response);

            if (!Array.isArray(products)) {
                throw new Error("The product service returned an invalid response.");
            }

            tableBody.innerHTML = "";

            emptyMessage.textContent = "No products found.";
            emptyMessage.hidden = products.length !== 0;

            products.forEach(product => {

                const row = document.createElement("tr");

                const values = [
                    product.id,
                    product.name,
                    product.category,
                    "Rs. " + product.price,
                    product.stock
                ];

                values.forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value;
                    row.appendChild(cell);
                });

                // STOCK STATUS
                const statusCell = document.createElement("td");
                const status = document.createElement("span");

                if (product.stock > 0) {
                    status.textContent = "In Stock";
                    status.className = "stock-status in-stock";
                } else {
                    status.textContent = "Out of Stock";
                    status.className = "stock-status out-of-stock";
                }

                statusCell.appendChild(status);
                row.appendChild(statusCell);

                // ACTION BUTTONS
                const actionCell = document.createElement("td");

                const featuresButton = document.createElement("button");
                featuresButton.textContent = "View Features";
                featuresButton.className = "features-btn";

                featuresButton.addEventListener("click", function () {
                    viewProductFeatures(product);
                });

                const editButton = document.createElement("button");
                editButton.textContent = "Edit";
                editButton.className = "edit-btn";
                editButton.addEventListener("click", function () {
                    editProduct(product);
                });

                const deleteButton = document.createElement("button");
                deleteButton.textContent = "Delete";
                deleteButton.className = "delete-btn";
                deleteButton.addEventListener("click", function () {
                    deleteProduct(product.id);
                });

                actionCell.appendChild(featuresButton);
                actionCell.appendChild(editButton);
                actionCell.appendChild(deleteButton);

                row.appendChild(actionCell);
                tableBody.appendChild(row);
            });

        } catch (error) {
            console.error(error);
            emptyMessage.textContent =
                "Could not load products. Check the connection and try again.";
            emptyMessage.hidden = false;
        }
    }

    // SHOW ADD PRODUCT FORM
    addButton.addEventListener("click", function () {

        productForm.reset();
        productId.value = "";

        formTitle.textContent = "Add New Product";
        formSection.style.display = "block";

        productName.focus();
    });


    // CANCEL FORM
    cancelButton.addEventListener("click", function () {

        productForm.reset();
        productId.value = "";

        formSection.style.display = "none";
    });

    
    // ADD OR UPDATE PRODUCT
    productForm.addEventListener("submit", async function (event) {

        event.preventDefault();

        const features = productFeatures.value
            .split(",")
            .map(feature => feature.trim())
            .filter(feature => feature !== "");

        const productData = {
            name: productName.value.trim(),
            category: productCategory.value.trim(),
            price: Number(productPrice.value),
            stock: Number(productStock.value),
            description: productDescription.value.trim(),
            features: features
        };

        const id = productId.value;

        const url = id ? API_URL + id : API_URL;
        const method = id ? "PUT" : "POST";

        try {

            const response = await fetch(url, {
                method: method,
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(productData)
            });

            const result = await readApiResponse(response);

            if (!response.ok) {
                alert(result.error || "Unable to save product.");
                return;
            }

            alert(result.message);

            productForm.reset();
            productId.value = "";
            formSection.style.display = "none";

            loadProducts();

        } catch (error) {
            console.error(error);
            alert("Something went wrong while saving the product.");
        }
    });


    // EDIT PRODUCT
    function editProduct(product) {

        productId.value = product.id;
        productName.value = product.name;
        productCategory.value = product.category;
        productPrice.value = product.price;
        productStock.value = product.stock;
        productDescription.value = product.description;

        productFeatures.value = Array.isArray(product.features)
            ? product.features.join(", ")
            : "";

        formTitle.textContent = "Edit Product";
        formSection.style.display = "block";

        productName.focus();
    }


    // DELETE PRODUCT
    async function deleteProduct(id) {

        const confirmed = confirm(
            "Are you sure you want to delete this product?"
        );

        if (!confirmed) {
            return;
        }

        try {

            const response = await fetch(API_URL + id, {
                method: "DELETE"
            });

            const result = await readApiResponse(response);

            if (!response.ok) {
                alert(result.error || "Unable to delete product.");
                return;
            }

            alert(result.message);

            loadProducts();

        } catch (error) {
            console.error(error);
            alert("Something went wrong while deleting the product.");
        }
    }

    // VIEW PRODUCT FEATURES
    function viewProductFeatures(product) {

        lastFeaturesTrigger = document.activeElement;
        featuresProductName.textContent = product.name;

        featuresList.innerHTML = "";

        const features = product.features || [];

        if (features.length === 0) {
            featuresList.textContent = "No features available for this product.";
        } else {

            features.forEach(feature => {

                const featureTag = document.createElement("span");

                featureTag.className = "feature-tag";
                featureTag.textContent = feature;

                featuresList.appendChild(featureTag);
            });
        }

        featuresModal.classList.add("active");
        featuresModal.setAttribute("aria-hidden", "false");
        closeFeaturesButton.focus();
    }

    // CLOSE FEATURES POPUP
    closeFeaturesButton.addEventListener("click", function () {
        featuresModal.classList.remove("active");
        featuresModal.setAttribute("aria-hidden", "true");
        if (lastFeaturesTrigger) {
            lastFeaturesTrigger.focus();
        }
    });

    // CLOSE WHEN CLICKING OUTSIDE POPUP
    featuresModal.addEventListener("click", function (event) {

        if (event.target === featuresModal) {
            featuresModal.classList.remove("active");
            featuresModal.setAttribute("aria-hidden", "true");
            if (lastFeaturesTrigger) {
                lastFeaturesTrigger.focus();
            }
        }
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape" && featuresModal.classList.contains("active")) {
            featuresModal.classList.remove("active");
            featuresModal.setAttribute("aria-hidden", "true");
            if (lastFeaturesTrigger) {
                lastFeaturesTrigger.focus();
            }
        }
    });

    // INITIAL PRODUCT LOAD
    loadProducts();
    
});
