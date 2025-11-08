// let userLatitude = null;
// let userLongitude = null;

// // ✅ Function to get user's geolocation
// function getLocation() {
//     if (navigator.geolocation) {
//         navigator.geolocation.getCurrentPosition(
//             (position) => {
//                 userLatitude = position.coords.latitude;
//                 userLongitude = position.coords.longitude;
//                 document.getElementById("location-status").innerText = `Location detected: ${userLatitude}, ${userLongitude}`;
//             },
//             (error) => {
//                 console.error("Geolocation error:", error);
//                 document.getElementById("location-status").innerText = "Location access denied!";
//             }
//         );
//     } else {
//         document.getElementById("location-status").innerText = "Geolocation not supported!";
//     }
// }

// // ✅ Function to predict house price
// async function predictPrice() {
//     let sqft = document.getElementById("sqft").value;
//     let bedrooms = document.getElementById("bedrooms").value;
//     let bathrooms = document.getElementById("bathrooms").value;
//     let balcony = document.getElementById("balcony").value; // ✅ Include balcony

//     let resultElement = document.getElementById("result");

//     // ✅ Ensure all inputs are provided
//     if (!sqft || !bedrooms || !bathrooms || !balcony) {
//         resultElement.innerText = "Please enter all values!";
//         return;
//     }

//     // ✅ Ensure geolocation is available
//     if (userLatitude === null || userLongitude === null) {
//         resultElement.innerText = "Fetching location... Please try again.";
//         return;
//     }

//     try {
//         let response = await fetch("http://127.0.0.1:5000/predict", {
//             method: "POST",
//             headers: { "Content-Type": "application/json" },
//             body: JSON.stringify({
//                 total_sqft: parseFloat(sqft),
//                 bedrooms: parseInt(bedrooms),
//                 bath: parseInt(bathrooms),
//                 balcony: parseInt(balcony),  // ✅ Include balcony in request
//                 latitude: userLatitude,
//                 longitude: userLongitude
//             })
//         });

//         let data = await response.json();
//         console.log("API Response:", data);

//         if (response.ok) {
//             resultElement.innerText = `Predicted Price: ₹${data.predicted_price_in_inr}`;
//         } else {
//             resultElement.innerText = `Error: ${data.error || "Unknown error"}`;
//         }
//     } catch (error) {
//         console.error("Error fetching prediction:", error);
//         resultElement.innerText = "Error fetching prediction!";
//     }
// }

// // ✅ Call getLocation() when the page loads
// window.onload = getLocation;
document.addEventListener('DOMContentLoaded', function() {
    // Initialize UI elements
    initializeTabs();
    initializeSliders();
    initializeValueButtons();
    setupLocationFunctionality();
    setupCalculationButtons();
    setupModalFunctionality();
    initializeCharts();
    
    // Simulate location detection
    simulateLocationDetection();
});

// ================= UI INITIALIZATION =================

function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            // Remove active class from all buttons and contents
            tabButtons.forEach(btn => btn.classList.remove('active'));
            tabContents.forEach(content => content.classList.remove('active'));
            
            // Add active class to clicked button and corresponding content
            button.classList.add('active');
            const tabId = button.getAttribute('data-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });
}

function initializeSliders() {
    // Initialize Square Feet slider
    const sqftSlider = document.getElementById('sqft-slider');
    const sqftInput = document.getElementById('sqft');
    
    if (sqftSlider && sqftInput) {
        noUiSlider.create(sqftSlider, {
            start: [1500],
            connect: 'lower',
            range: {
                'min': 500,
                '25%': 1000,
                '50%': 2000,
                '75%': 3000,
                'max': 5000
            },
            format: {
                to: value => Math.round(value),
                from: value => Math.round(value)
            },
            tooltips: true,
            pips: {
                mode: 'positions',
                values: [0, 25, 50, 75, 100],
                density: 5
            }
        });

        // Connect slider with input
        sqftSlider.noUiSlider.on('update', function(values, handle) {
            sqftInput.value = values[handle];
        });
        
        sqftInput.addEventListener('change', function() {
            sqftSlider.noUiSlider.set(this.value);
        });
        
        // Set initial value
        sqftInput.value = 1500;
    }
}

function initializeValueButtons() {
    const valueButtons = document.querySelectorAll('.value-btn');
    
    valueButtons.forEach(button => {
        button.addEventListener('click', () => {
            // Get the target input and value
            const targetInput = button.getAttribute('data-for');
            const value = button.getAttribute('data-value');
            
            // Remove active class from all buttons in same group
            const buttonsInGroup = document.querySelectorAll(`.value-btn[data-for="${targetInput}"]`);
            buttonsInGroup.forEach(btn => btn.classList.remove('active'));
            
            // Add active class to clicked button
            button.classList.add('active');
            
            // Update hidden input value
            document.getElementById(targetInput).value = value;
        });
    });
}

// ================= LOCATION FUNCTIONALITY =================

function setupLocationFunctionality() {
    const changeLocationBtn = document.getElementById('change-location');
    
    if (changeLocationBtn) {
        changeLocationBtn.addEventListener('click', () => {
            // Show location modal
            document.getElementById('location-modal').style.display = 'flex';
        });
    }
}

function simulateLocationDetection() {
    const locationStatus = document.getElementById('location-status');
    const locationDetails = document.getElementById('location-details');
    const addressDisplay = document.getElementById('address-display');
    
    // Simulate loading
    setTimeout(() => {
        // Update UI
        locationStatus.classList.add('hidden');
        locationDetails.classList.remove('hidden');
        
        // Set a default location
        addressDisplay.innerHTML = '<i class="fas fa-map-marker-alt"></i> Indiranagar, Bengaluru';
        
        // Store location data
        window.locationData = {
            area: 'Indiranagar',
            latitude: 12.9784,
            longitude: 77.6408
        };
    }, 2000);
}

function setupModalFunctionality() {
    const modal = document.getElementById('location-modal');
    const closeBtn = document.querySelector('.close-modal');
    const confirmBtn = document.getElementById('confirm-location');
    const searchBtn = document.getElementById('search-location-btn');
    const searchInput = document.getElementById('location-search');
    const latInput = document.getElementById('latitude-input');
    const lngInput = document.getElementById('longitude-input');
    const addressDisplay = document.getElementById('address-display');
    
    // Close modal on X click
    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            modal.style.display = 'none';
        });
    }
    
    // Close modal when clicking outside
    window.addEventListener('click', (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
    
    // Setup search functionality
    if (searchBtn && searchInput) {
        searchBtn.addEventListener('click', () => {
            const searchValue = searchInput.value.trim();
            if (searchValue) {
                // Simulate search - in real app would call a geocoding API
                simulateAreaSearch(searchValue);
            }
        });
        
        // Allow search on Enter key
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                searchBtn.click();
            }
        });
    }
    
    // Setup confirmation
    if (confirmBtn) {
        confirmBtn.addEventListener('click', () => {
            // Get location from inputs
            let area = searchInput.value.trim();
            const lat = parseFloat(latInput.value) || 0;
            const lng = parseFloat(lngInput.value) || 0;
            
            // Validate inputs
            if (!area && (lat === 0 || lng === 0)) {
                alert('Please enter a location or valid coordinates');
                return;
            }
            
            // If only coordinates were provided
            if (!area && lat !== 0 && lng !== 0) {
                area = `Custom Location (${lat.toFixed(4)}, ${lng.toFixed(4)})`;
            }
            
            // Update UI and store data
            addressDisplay.innerHTML = `<i class="fas fa-map-marker-alt"></i> ${area}, Bengaluru`;
            window.locationData = {
                area: area,
                latitude: lat,
                longitude: lng
            };
            
            // Close modal
            modal.style.display = 'none';
        });
    }
}

function simulateAreaSearch(searchTerm) {
    // This would normally call a geocoding API
    // For demo purposes, we'll use predefined areas
    
    const locationData = {
        'indiranagar': { lat: 12.9784, lng: 77.6408 },
        'koramangala': { lat: 12.9350, lng: 77.6203 },
        'whitefield': { lat: 12.9698, lng: 77.7500 },
        'electronic city': { lat: 12.8399, lng: 77.6770 },
        'jp nagar': { lat: 12.9077, lng: 77.5958 },
        'marathahalli': { lat: 12.9591, lng: 77.6974 },
        'jayanagar': { lat: 12.9250, lng: 77.5938 },
        'hsr layout': { lat: 12.9116, lng: 77.6474 }
    };
    
    // Normalize search term
    const normalizedSearch = searchTerm.toLowerCase();
    let found = false;
    
    // Find matching location
    for (const [area, coords] of Object.entries(locationData)) {
        if (area.includes(normalizedSearch) || normalizedSearch.includes(area)) {
            // Update inputs
            document.getElementById('latitude-input').value = coords.lat;
            document.getElementById('longitude-input').value = coords.lng;
            found = true;
            break;
        }
    }
    
    if (!found) {
        alert('Location not found. Please try a different area in Bengaluru or enter coordinates manually.');
    }
}

// ================= PRICE CALCULATION =================

function setupCalculationButtons() {
    const predictBtn = document.getElementById('predict-btn');
    const shareBtn = document.getElementById('share-btn');
    const printBtn = document.getElementById('print-btn');
    
    if (predictBtn) {
        predictBtn.addEventListener('click', calculatePrice);
    }
    
    if (shareBtn) {
        shareBtn.addEventListener('click', () => {
            alert('Share functionality would be implemented here. This would typically create a shareable link or allow sending via email/messaging.');
        });
    }
    
    if (printBtn) {
        printBtn.addEventListener('click', () => {
            window.print();
        });
    }
}

function calculatePrice() {
    // Get input values
    const sqft = parseInt(document.getElementById('sqft').value) || 0;
    const bedrooms = parseInt(document.getElementById('bedrooms').value) || 0;
    const bathrooms = parseInt(document.getElementById('bathrooms').value) || 0;
    const balcony = parseInt(document.getElementById('balcony').value) || 0;
    const areaType = document.getElementById('area-type').value;
    
    // Validate inputs
    if (sqft < 500) {
        alert('Please enter a valid square footage (minimum 500 sq ft)');
        return;
    }
    
    // Get location data
    const location = window.locationData || { area: 'Unknown', latitude: 0, longitude: 0 };
    
    // Base price calculation (in a real app this would be based on a trained ML model)
    // This is a simplified formula for demonstration
    const basePrice = calculateBasePricePerSqFt(location.area) * sqft;
    
    // Adjustments
    const bedroomFactor = bedrooms * 200000;  // Each bedroom adds value
    const bathroomFactor = bathrooms * 150000;  // Each bathroom adds value
    const balconyFactor = balcony * 100000;  // Each balcony adds value
    
    // Area type adjustment
    let areaTypeFactor = 1.0;
    switch (areaType) {
        case 'Super built-up Area':
            areaTypeFactor = 0.85;  // Adjusted down as super built-up includes common areas
            break;
        case 'Built-up Area':
            areaTypeFactor = 0.95;  // Standard rate
            break;
        case 'Carpet Area':
            areaTypeFactor = 1.2;   // Premium for actual usable space
            break;
        case 'Plot Area':
            areaTypeFactor = 0.75;  // Land only, needs construction
            break;
    }
    
    // Final price calculation
    const totalPrice = (basePrice + bedroomFactor + bathroomFactor + balconyFactor) * areaTypeFactor;
    
    // Display results
    displayResults(totalPrice);
    
    // Generate and display area insights
    generateAreaInsights(location);
}

function calculateBasePricePerSqFt(area) {
    // Premium areas command higher prices
    const areaPricing = {
        'indiranagar': 12000,
        'koramangala': 13000,
        'jayanagar': 11000,
        'whitefield': 8000,
        'electronic city': 6500,
        'marathahalli': 7500,
        'hsr layout': 10000,
        'jp nagar': 9000
    };
    
    // Normalize area name for comparison
    const normalizedArea = area.toLowerCase();
    
    // Find matching area or use default
    for (const [key, value] of Object.entries(areaPricing)) {
        if (normalizedArea.includes(key) || key.includes(normalizedArea)) {
            return value;
        }
    }
    
    // Default price if no match found
    return 8500;  // Average price per sqft in Bengaluru
}

function displayResults(price) {
    // Round to nearest lakh
    const roundedPrice = Math.round(price / 100000) * 100000;
    
    // Format in Indian numbering system
    const formattedINR = formatIndianCurrency(roundedPrice);
    
    // Currency conversions (would use real exchange rates in production)
    const usdPrice = Math.round(roundedPrice / 83);  // Approximate INR to USD rate
    const eurPrice = Math.round(roundedPrice / 90);  // Approximate INR to EUR rate
    const gbpPrice = Math.round(roundedPrice / 105); // Approximate INR to GBP rate
    
    // Update display
    document.getElementById('result-inr').textContent = `₹${formattedINR}`;
    document.getElementById('result-usd').textContent = `$${formatNumber(usdPrice)}`;
    document.getElementById('result-eur').textContent = `€${formatNumber(eurPrice)}`;
    document.getElementById('result-gbp').textContent = `£${formatNumber(gbpPrice)}`;
    
    // Calculate and display loan details
    const loanAmount = Math.round(roundedPrice * 0.8);  // 80% loan
    const interestRate = 0.07;  // 7% interest rate
    const loanTermYears = 20;
    const monthlyEMI = calculateEMI(loanAmount, interestRate, loanTermYears);
    
    document.getElementById('loan-amount').textContent = `₹${formatIndianCurrency(loanAmount)}`;
    document.getElementById('emi-amount').textContent = `₹${formatIndianCurrency(Math.round(monthlyEMI))}`;
    
    // Show result container
    document.getElementById('result-container').classList.remove('hidden');
}

function formatIndianCurrency(amount) {
    // Convert to string
    const numStr = amount.toString();
    
    if (numStr.length <= 3) {
        return numStr;
    }
    
    // Format with commas (Indian system: 1,00,000 instead of 100,000)
    let formattedOutput = '';
    let firstGroup = numStr.length % 3 || 3;  // First group can be 1, 2, or 3 digits
    
    formattedOutput += numStr.substring(0, firstGroup);
    
    for (let i = firstGroup; i < numStr.length; i += 2) {
        formattedOutput += ',' + numStr.substring(i, Math.min(i + 2, numStr.length));
    }
    
    return formattedOutput;
}

function formatNumber(number) {
    // Format with commas (Western system: 100,000)
    return number.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

function calculateEMI(principal, annualRate, years) {
    const monthlyRate = annualRate / 12;
    const totalMonths = years * 12;
    
    // EMI formula: P * r * (1+r)^n / ((1+r)^n - 1)
    const emi = principal * monthlyRate * Math.pow(1 + monthlyRate, totalMonths) / 
        (Math.pow(1 + monthlyRate, totalMonths) - 1);
    
    return emi;
}

function generateAreaInsights(location) {
    // In a real app, this would fetch data from an API
    // For demo, we'll generate data based on the area
    
    // Determine walkability score and amenity counts based on area
    let walkabilityScore, restaurants, shopping, education, healthcare;
    
    const area = location.area.toLowerCase();
    
    if (area.includes('indiranagar') || area.includes('koramangala') || 
        area.includes('jayanagar') || area.includes('hsr')) {
        // Premium areas have high walkability
        walkabilityScore = Math.floor(Math.random() * 15) + 75;  // 75-90
        restaurants = Math.floor(Math.random() * 50) + 100;     // 100-150
        shopping = Math.floor(Math.random() * 30) + 50;         // 50-80
        education = Math.floor(Math.random() * 15) + 15;        // 15-30
        healthcare = Math.floor(Math.random() * 10) + 20;       // 20-30
    } 
    else if (area.includes('whitefield') || area.includes('electronic') || 
             area.includes('marathahalli')) {
        // Tech hub areas have medium walkability
        walkabilityScore = Math.floor(Math.random() * 20) + 55;  // 55-75
        restaurants = Math.floor(Math.random() * 40) + 60;      // 60-100
        shopping = Math.floor(Math.random() * 20) + 30;         // 30-50
        education = Math.floor(Math.random() * 10) + 10;        // 10-20
        healthcare = Math.floor(Math.random() * 10) + 10;       // 10-20
    }
    else {
        // Other areas have varied walkability
        walkabilityScore = Math.floor(Math.random() * 30) + 40;  // 40-70
        restaurants = Math.floor(Math.random() * 30) + 30;      // 30-60
        shopping = Math.floor(Math.random() * 15) + 15;         // 15-30
        education = Math.floor(Math.random() * 10) + 5;         // 5-15
        healthcare = Math.floor(Math.random() * 8) + 5;         // 5-13
    }
    
    // Update UI with insights
    document.getElementById('walkability-number').textContent = walkabilityScore;
    document.getElementById('restaurants-count').textContent = restaurants;
    document.getElementById('shopping-count').textContent = shopping;
    document.getElementById('education-count').textContent = education;
    document.getElementById('healthcare-count').textContent = healthcare;
    
    // Add color coding to walkability score
    const scoreCircle = document.querySelector('.score-circle');
    if (scoreCircle) {
        // Remove any existing classes
        scoreCircle.classList.remove('high', 'medium', 'low');
        
        if (walkabilityScore >= 75) {
            scoreCircle.classList.add('high');
        } else if (walkabilityScore >= 50) {
            scoreCircle.classList.add('medium');
        } else {
            scoreCircle.classList.add('low');
        }
    }
}

// ================= CHART INITIALIZATION =================

function initializeCharts() {
    // Initialize charts when insights tab is selected
    const insightsTab = document.querySelector('.tab-btn[data-tab="insights"]');
    if (insightsTab) {
        insightsTab.addEventListener('click', () => {
            if (!window.chartsInitialized) {
                createAreaPriceChart();
                createFactorsChart();
                window.chartsInitialized = true;
            }
        });
    }
}

function createAreaPriceChart() {
    const ctx = document.getElementById('area-price-chart');
    if (!ctx) return;
    
    const chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Indiranagar', 'Koramangala', 'Whitefield', 'Electronic City', 'JP Nagar', 'HSR Layout'],
            datasets: [{
                label: 'Avg. Price per sqft (₹)',
                data: [12000, 13000, 8000, 6500, 9000, 10000],
                backgroundColor: [
                    'rgba(75, 192, 192, 0.7)',
                    'rgba(153, 102, 255, 0.7)',
                    'rgba(255, 159, 64, 0.7)',
                    'rgba(54, 162, 235, 0.7)',
                    'rgba(255, 206, 86, 0.7)',
                    'rgba(255, 99, 132, 0.7)'
                ],
                borderColor: [
                    'rgba(75, 192, 192, 1)',
                    'rgba(153, 102, 255, 1)',
                    'rgba(255, 159, 64, 1)',
                    'rgba(54, 162, 235, 1)',
                    'rgba(255, 206, 86, 1)',
                    'rgba(255, 99, 132, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: 'Price per sqft (₹)'
                    }
                },
                x: {
                    title: {
                        display: true,
                        text: 'Location'
                    }
                }
            }
        }
    });
}

function createFactorsChart() {
    const ctx = document.getElementById('factors-chart');
    if (!ctx) return;
    
    const chart = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Location', 'Size', 'Bedrooms', 'Bathrooms', 'Amenities', 'Age of Property'],
            datasets: [{
                label: 'Impact on Price',
                data: [90, 75, 60, 50, 40, 30],
                backgroundColor: 'rgba(54, 162, 235, 0.2)',
                borderColor: 'rgba(54, 162, 235, 1)',
                pointBackgroundColor: 'rgba(54, 162, 235, 1)',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: 'rgba(54, 162, 235, 1)'
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        stepSize: 20
                    }
                }
            }
        }
    });
}