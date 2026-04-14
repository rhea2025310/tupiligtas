/**
 * GIS Utilities for Tupi Community Issue Monitoring System
 * Provides spatial analysis and validation functions
 */

class GISUtils {
    constructor() {
        this.municipalBoundary = null;
        this.barangays = null;
        this.isLoaded = false;
    }

    /**
     * Load GeoJSON data from files
     */
    async loadGeoData() {
        try {
            // Load municipal boundary
            const boundaryResponse = await fetch('/static/js/tupi_boundary.geojson');
            this.municipalBoundary = await boundaryResponse.json();
            
            // Load barangays
            const barangaysResponse = await fetch('/static/js/tupi_barangays_v2.geojson');
            this.barangays = await barangaysResponse.json();
            
            this.isLoaded = true;
            console.log('GIS data loaded successfully');
            return true;
        } catch (error) {
            console.error('Error loading GIS data:', error);
            return false;
        }
    }

    /**
     * Point-in-polygon algorithm (Ray Casting)
     * @param {number} lat - Latitude
     * @param {number} lng - Longitude
     * @param {Array} polygon - Polygon coordinates
     * @returns {boolean} True if point is inside polygon
     */
    isPointInPolygon(lat, lng, polygon) {
        let inside = false;
        const x = lng;
        const y = lat;
        
        for (let i = 0, j = polygon.length - 1; i < polygon.length; j = i++) {
            const xi = polygon[i][0];
            const yi = polygon[i][1];
            const xj = polygon[j][0];
            const yj = polygon[j][1];
            
            const intersect = ((yi > y) !== (yj > y))
                && (x < (xj - xi) * (y - yi) / (yj - yi) + xi);
            if (intersect) inside = !inside;
        }
        
        return inside;
    }

    /**
     * Check if point is within Tupi municipal boundary
     * @param {number} lat - Latitude
     * @param {number} lng - Longitude
     * @returns {boolean} True if point is within Tupi
     */
    isWithinTupi(lat, lng) {
        if (!this.isLoaded || !this.municipalBoundary) {
            console.error('GIS data not loaded');
            return false;
        }

        const boundary = this.municipalBoundary.features[0];
        const coords = boundary.geometry.coordinates[0];
        
        return this.isPointInPolygon(lat, lng, coords);
    }

    /**
     * Find which barangay contains the given point
     * @param {number} lat - Latitude
     * @param {number} lng - Longitude
     * @returns {Object|null} Barangay info or null if not found
     */
    findBarangay(lat, lng) {
        if (!this.isLoaded || !this.barangays) {
            console.error('GIS data not loaded');
            return null;
        }

        for (const barangay of this.barangays.features) {
            const coords = barangay.geometry.coordinates[0];
            if (this.isPointInPolygon(lat, lng, coords)) {
                return {
                    name: barangay.properties.name,
                    type: barangay.properties.type,
                    zone: barangay.properties.zone,
                    population: barangay.properties.population
                };
            }
        }
        
        return null;
    }

    /**
     * Get municipal boundary bounds for map fitting
     * @returns {Array} [[south, west], [north, east]]
     */
    getMunicipalBounds() {
        if (!this.isLoaded || !this.municipalBoundary) {
            return null;
        }

        const coords = this.municipalBoundary.features[0].geometry.coordinates[0];
        let minLat = Infinity, maxLat = -Infinity;
        let minLng = Infinity, maxLng = -Infinity;

        coords.forEach(coord => {
            const [lng, lat] = coord;
            minLat = Math.min(minLat, lat);
            maxLat = Math.max(maxLat, lat);
            minLng = Math.min(minLng, lng);
            maxLng = Math.max(maxLng, lng);
        });

        return [[minLat, minLng], [maxLat, maxLng]];
    }

    /**
     * Reverse geocoding using OpenStreetMap Nominatim
     * @param {number} lat - Latitude
     * @param {number} lng - Longitude
     * @returns {Promise<Object>} Address information
     */
    async reverseGeocode(lat, lng) {
        try {
            const response = await fetch(
                `https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&zoom=18&addressdetails=1`,
                {
                    headers: {
                        'User-Agent': 'Tupi Community Monitoring System'
                    }
                }
            );
            
            const data = await response.json();
            
            return {
                display_name: data.display_name || '',
                address: {
                    road: data.address?.road || '',
                    house_number: data.address?.house_number || '',
                    suburb: data.address?.suburb || '',
                    city: data.address?.city || '',
                    county: data.address?.county || '',
                    state: data.address?.state || ''
                }
            };
        } catch (error) {
            console.error('Reverse geocoding error:', error);
            return {
                display_name: '',
                address: {
                    road: '',
                    house_number: '',
                    suburb: '',
                    city: '',
                    county: '',
                    state: ''
                }
            };
        }
    }

    /**
     * Calculate distance between two points (Haversine formula)
     * @param {number} lat1 - First point latitude
     * @param {number} lng1 - First point longitude
     * @param {number} lat2 - Second point latitude
     * @param {number} lng2 - Second point longitude
     * @returns {number} Distance in kilometers
     */
    calculateDistance(lat1, lng1, lat2, lng2) {
        const R = 6371; // Earth's radius in kilometers
        const dLat = this.toRadians(lat2 - lat1);
        const dLng = this.toRadians(lng2 - lng1);
        
        const a = Math.sin(dLat / 2) * Math.sin(dLat / 2) +
                  Math.cos(this.toRadians(lat1)) * Math.cos(this.toRadians(lat2)) *
                  Math.sin(dLng / 2) * Math.sin(dLng / 2);
        
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
        return R * c;
    }

    /**
     * Convert degrees to radians
     * @param {number} degrees - Angle in degrees
     * @returns {number} Angle in radians
     */
    toRadians(degrees) {
        return degrees * (Math.PI / 180);
    }

    /**
     * Get all barangays information
     * @returns {Array} List of barangay data
     */
    getAllBarangays() {
        if (!this.isLoaded || !this.barangays) {
            return [];
        }

        return this.barangays.features.map(barangay => ({
            name: barangay.properties.name,
            type: barangay.properties.type,
            zone: barangay.properties.zone,
            population: barangay.properties.population
        }));
    }

    /**
     * Get barangays by type
     * @param {string} type - 'urban' or 'rural'
     * @returns {Array} Filtered list of barangays
     */
    getBarangaysByType(type) {
        return this.getAllBarangays().filter(barangay => barangay.type === type);
    }

    /**
     * Get barangays by zone
     * @param {string} zone - 'central', 'western', 'eastern', 'northern', 'southern'
     * @returns {Array} Filtered list of barangays
     */
    getBarangaysByZone(zone) {
        return this.getAllBarangays().filter(barangay => barangay.zone === zone);
    }
}

// Export for use in other modules
window.GISUtils = GISUtils;
