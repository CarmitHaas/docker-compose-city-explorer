document.addEventListener('DOMContentLoaded', function() {
    // Initialize the map centered on San Francisco
    const map = L.map('map').setView([37.7749, -122.4194], 13);
    
    // Add tile layer
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    
    // Store markers and data
    let markers = [];
    let locations = [];
    
    // Function to fetch locations from API
    async function fetchLocations(type = 'all') {
        try {
            const url = type === 'all' ? '/api/locations' : `/api/locations/${type}`;
            const response = await fetch(url);
            
            if (!response.ok) {
                throw new Error(`HTTP error! Status: ${response.status}`);
            }
            
            const data = await response.json();
            return data;
        } catch (error) {
            console.error('Error fetching locations:', error);
            return [];
        }
    }
    
    // Function to display locations on map and list
    function displayLocations(locationsData) {
        // Clear previous markers and list
        markers.forEach(marker => map.removeLayer(marker));
        markers = [];
        
        const locationList = document.getElementById('location-list');
        locationList.innerHTML = '';
        
        // Store the fetched locations
        locations = locationsData;
        
        // Add new markers and list items
        locationsData.forEach(location => {
            // Create marker
            const marker = L.marker([location.coordinates.lat, location.coordinates.lng])
                .addTo(map)
                .bindPopup(`<b>${location.name}</b><br>${location.description}`);
            
            markers.push(marker);
            
            // Create list item
            const listItem = document.createElement('div');
            listItem.className = 'location-item';
            listItem.innerHTML = `
                <h3>${location.name}</h3>
                <p><strong>Type:</strong> ${location.type}</p>
                <p>${location.description}</p>
            `;
            
            // Click event for list item
            listItem.addEventListener('click', () => {
                map.setView([location.coordinates.lat, location.coordinates.lng], 15);
                marker.openPopup();
            });
            
            locationList.appendChild(listItem);
        });
        
        // If there are locations, fit the map to show all markers
        if (markers.length > 0) {
            const group = new L.featureGroup(markers);
            map.fitBounds(group.getBounds());
        }
    }
    
    // Initial load of all locations
    fetchLocations().then(displayLocations);
    
    // Set up filter buttons
    const filterButtons = document.querySelectorAll('.filter-btn');
    filterButtons.forEach(button => {
        button.addEventListener('click', async () => {
            // Update active button
            filterButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
            
            // Get filter type
            const type = button.getAttribute('data-type');
            
            // Fetch and display filtered locations
            const filteredLocations = await fetchLocations(type === 'all' ? 'all' : type);
            displayLocations(filteredLocations);
        });
    });
});