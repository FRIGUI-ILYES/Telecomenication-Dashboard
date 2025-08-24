// Wait for the DOM to be fully loaded
let domInitialized = false;

document.addEventListener('DOMContentLoaded', function() {
    if (domInitialized) return;
    domInitialized = true;
    
    // Initialize animations for cards with staggered effect
    animateStatCards();
    
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize smooth scrolling for all anchor links
    initializeSmoothScrolling();
    
    // Add hover effects to chart containers
    addChartHoverEffects();
    
    // Initialize page transition effects
    initializePageTransitions();
    
    // Add ripple effect to buttons
    addButtonRippleEffect();
    
    // Apply dark theme to all Plotly charts
    applyDarkThemeToPlotly();
    
    // Apply theme to DatePicker components
    applyThemeToDatePickers();
    
    // Set up a mutation observer to handle dynamically added DatePickers
    setupDatePickerObserver();
});

// Cleanup function to prevent memory leaks
function cleanupObservers() {
    if (datePickerObserver) {
        datePickerObserver.disconnect();
        datePickerObserver = null;
    }
    if (animationObserver) {
        animationObserver.disconnect();
        animationObserver = null;
    }
    if (window.datePickerThemeTimeout) {
        clearTimeout(window.datePickerThemeTimeout);
    }
}

// Cleanup on page unload
window.addEventListener('beforeunload', cleanupObservers);

// Add staggered animation to stat cards
let animationObserver = null;

function animateStatCards() {
    // Disconnect existing observer if it exists
    if (animationObserver) {
        animationObserver.disconnect();
    }
    
    const cards = document.querySelectorAll('.stat-card, .kpi-card, .card');
    
    // Create intersection observer to trigger animations when elements come into view
    animationObserver = new IntersectionObserver((entries) => {
        entries.forEach((entry, index) => {
            if (entry.isIntersecting && !entry.target.classList.contains('fade-in')) {
                // Add staggered delay based on element index
                setTimeout(() => {
                    entry.target.classList.add('fade-in');
                    animationObserver.unobserve(entry.target);
                }, index * 100);
            }
        });
    }, { threshold: 0.1 });
    
    // Observe each card
    cards.forEach(card => {
        if (!card.classList.contains('fade-in')) {
            animationObserver.observe(card);
        }
    });
    
    // Add hover effects to stat cards (only if not already added)
    cards.forEach(card => {
        if (!card.hasAttribute('data-hover-initialized')) {
            card.setAttribute('data-hover-initialized', 'true');
            
            card.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-8px)';
                this.style.boxShadow = '0 15px 30px rgba(0, 0, 0, 0.1)';
            });
            
            card.addEventListener('mouseleave', function() {
                this.style.transform = '';
                this.style.boxShadow = '';
            });
        }
    });
}

// Initialize enhanced tooltips with animations
function initializeTooltips() {
    const tooltips = document.querySelectorAll('[data-tooltip]');
    
    tooltips.forEach(tooltip => {
        tooltip.addEventListener('mouseenter', (e) => {
            const tooltipText = e.target.getAttribute('data-tooltip');
            
            // Remove any existing tooltips
            const existingTooltips = document.querySelectorAll('.custom-tooltip');
            existingTooltips.forEach(t => t.remove());
            
            // Create new tooltip
            const tooltipEl = document.createElement('div');
            tooltipEl.className = 'custom-tooltip';
            tooltipEl.textContent = tooltipText;
            tooltipEl.style.opacity = '0';
            document.body.appendChild(tooltipEl);
            
            // Position the tooltip
            const rect = e.target.getBoundingClientRect();
            tooltipEl.style.position = 'absolute';
            tooltipEl.style.top = `${rect.bottom + 10}px`;
            tooltipEl.style.left = `${rect.left + (rect.width/2) - (tooltipEl.offsetWidth/2)}px`;
            
            // Animate the tooltip
            setTimeout(() => {
                tooltipEl.style.opacity = '1';
                tooltipEl.style.transform = 'translateY(0)';
                tooltipEl.style.transition = 'opacity 0.3s, transform 0.3s';
            }, 10);
        });
        
        tooltip.addEventListener('mouseleave', () => {
            const tooltips = document.querySelectorAll('.custom-tooltip');
            tooltips.forEach(tooltip => {
                tooltip.style.opacity = '0';
                tooltip.style.transform = 'translateY(-10px)';
                
                // Remove after animation completes
                setTimeout(() => {
                    tooltip.remove();
                }, 300);
            });
        });
    });
}

// Initialize smooth scrolling for anchor links
function initializeSmoothScrolling() {
    const links = document.querySelectorAll('a[href^="#"]');
    
    links.forEach(link => {
        link.addEventListener('click', function(e) {
            const targetId = this.getAttribute('href');
            
            // Skip if it's just "#" or empty
            if (targetId === '#' || !targetId) return;
            
            const targetElement = document.querySelector(targetId);
            
            if (targetElement) {
                e.preventDefault();
                scrollToSection(targetId.substring(1));
            }
        });
    });
}

// Add hover effects to chart containers
function addChartHoverEffects() {
    const chartContainers = document.querySelectorAll('.chart-container');
    
    chartContainers.forEach(container => {
        container.addEventListener('mouseenter', function() {
            // Add subtle highlight effect
            this.style.boxShadow = '0 8px 30px rgba(0, 0, 0, 0.1)';
            this.style.transform = 'translateY(-3px)';
        });
        
        container.addEventListener('mouseleave', function() {
            this.style.boxShadow = '';
            this.style.transform = '';
        });
    });
}

// Initialize page transition effects
function initializePageTransitions() {
    // Add page transition classes to content container
    const content = document.getElementById('page-content');
    if (content) {
        content.classList.add('page-transition');
    }
    
    // Listen for Dash page changes
    document.addEventListener('dash-page-changed', function() {
        if (content) {
            content.classList.add('page-enter');
            setTimeout(() => {
                content.classList.remove('page-enter');
            }, 300);
        }
    });
}

// Add ripple effect to buttons
function addButtonRippleEffect() {
    const buttons = document.querySelectorAll('.btn');
    
    buttons.forEach(button => {
        button.addEventListener('click', function(e) {
            const rect = this.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const ripple = document.createElement('span');
            ripple.className = 'ripple-effect';
            ripple.style.left = `${x}px`;
            ripple.style.top = `${y}px`;
            
            this.appendChild(ripple);
            
            setTimeout(() => {
                ripple.remove();
            }, 600);
        });
    });
}

// Function to toggle collapsible sections with animation
function toggleCollapse(elementId) {
    const element = document.getElementById(elementId);
    
    if (!element) return;
    
    if (element.style.maxHeight) {
        element.style.maxHeight = null;
        element.classList.remove('expanded');
    } else {
        element.style.maxHeight = `${element.scrollHeight}px`;
        element.classList.add('expanded');
    }
}

// Function to apply custom theme colors with smooth transitions
function applyTheme(theme) {
    const root = document.documentElement;
    
    // Add transition to root element for smooth color changes
    root.style.transition = 'all 0.5s ease';
    
    switch (theme) {
        case 'dark':
            root.style.setProperty('--background-color', '#121212');
            root.style.setProperty('--text-color', '#ffffff');
            root.style.setProperty('--primary-color', '#F87060');
            document.body.classList.add('dark-theme');
            break;
        case 'light':
            root.style.setProperty('--background-color', '#F8F9FA');
            root.style.setProperty('--text-color', '#333333');
            document.body.classList.remove('dark-theme');
            break;
        case 'high-contrast':
            root.style.setProperty('--primary-color', '#F87060');
            root.style.setProperty('--secondary-color', '#102542');
            root.style.setProperty('--accent-color', '#F87060');
            root.style.setProperty('--background-color', '#FFFFFF');
            root.style.setProperty('--text-color', '#000000');
            document.body.classList.remove('dark-theme');
            break;
        default:
            // Reset to default Tunisie Telecom theme
            root.style.setProperty('--primary-color', '#102542');
            root.style.setProperty('--secondary-color', '#F87060');
            root.style.setProperty('--accent-color', '#F87060');
            root.style.setProperty('--light-accent', '#F8706020');
            root.style.setProperty('--background-color', '#F8F9FA');
            root.style.setProperty('--text-color', '#2D3748');
            document.body.classList.remove('dark-theme');
    }
    
    // Save theme preference to localStorage
    localStorage.setItem('preferredTheme', theme);
    
    // Remove transition after theme is applied
    setTimeout(() => {
        root.style.transition = '';
    }, 500);
}

// Load saved theme preference if exists
function loadSavedTheme() {
    const savedTheme = localStorage.getItem('preferredTheme');
    if (savedTheme) {
        applyTheme(savedTheme);
    }
}

// Smooth scroll to section with enhanced animation
function scrollToSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (section) {
        window.scrollTo({
            top: section.offsetTop - 70, // Adjust for header height
            behavior: 'smooth'
        });
        
        // Add highlight effect to the section
        section.classList.add('highlight-section');
        setTimeout(() => {
            section.classList.remove('highlight-section');
        }, 2000);
    }
}

// Export data to CSV with improved UX
function exportToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    // Show loading indicator
    const loadingIndicator = document.createElement('div');
    loadingIndicator.className = 'export-loading';
    loadingIndicator.innerHTML = '<span>Exporting data...</span>';
    document.body.appendChild(loadingIndicator);
    
    setTimeout(() => {
        let csvContent = "data:text/csv;charset=utf-8,";
        
        // Get headers
        const headers = Array.from(table.querySelectorAll('th'))
            .map(header => `"${header.textContent.trim().replace(/"/g, '""')}"`);
        csvContent += headers.join(',') + '\n';
        
        // Get rows
        const rows = table.querySelectorAll('tbody tr');
        rows.forEach(row => {
            const rowData = Array.from(row.querySelectorAll('td'))
                .map(cell => `"${cell.textContent.trim().replace(/"/g, '""')}"`);
            csvContent += rowData.join(',') + '\n';
        });
        
        // Create download link
        const encodedUri = encodeURI(csvContent);
        const link = document.createElement('a');
        link.setAttribute('href', encodedUri);
        link.setAttribute('download', `${filename}.csv`);
        document.body.appendChild(link);
        link.click();
        
        // Remove link and loading indicator
        document.body.removeChild(link);
        document.body.removeChild(loadingIndicator);
        
        // Show success message
        const successMessage = document.createElement('div');
        successMessage.className = 'export-success';
        successMessage.innerHTML = '<span>Export successful!</span>';
        document.body.appendChild(successMessage);
        
        setTimeout(() => {
            successMessage.style.opacity = '0';
            setTimeout(() => {
                document.body.removeChild(successMessage);
            }, 300);
        }, 2000);
    }, 500);
}

// Print specific section with improved styling
function printSection(sectionId) {
    const section = document.getElementById(sectionId);
    if (!section) return;
    
    // Show loading indicator
    const loadingIndicator = document.createElement('div');
    loadingIndicator.className = 'print-loading';
    loadingIndicator.innerHTML = '<span>Preparing for print...</span>';
    document.body.appendChild(loadingIndicator);
    
    setTimeout(() => {
        const printWindow = window.open('', '_blank');
        printWindow.document.write('<html><head><title>Tunisie Telecom - Print</title>');
        printWindow.document.write('<link rel="stylesheet" href="/assets/styles.css">');
        printWindow.document.write('<style>body { padding: 20px; font-family: "Inter", sans-serif; } .print-header { text-align: center; margin-bottom: 20px; } .print-logo { max-width: 150px; } .print-date { color: #777; margin-top: 10px; } .print-content { margin-top: 30px; }</style>');
        printWindow.document.write('</head><body>');
        printWindow.document.write('<div class="print-header"><img src="/assets/logo.svg" class="print-logo"><h2>Tunisie Telecom</h2><div class="print-date">Generated on: ' + new Date().toLocaleDateString() + '</div></div>');
        printWindow.document.write(`<div class="print-content">${section.innerHTML}</div>`);
        printWindow.document.write('</body></html>');
        
        printWindow.document.close();
        
        // Remove loading indicator
        document.body.removeChild(loadingIndicator);
        
        printWindow.focus();
        setTimeout(() => {
            printWindow.print();
            printWindow.close();
        }, 500);
    }, 500);
}

// Function to show loading indicator with animation
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = '<div class="loading-spinner"><div class="spinner-inner"></div></div>';
        element.classList.add('loading-container');
    }
}

// Function to hide loading indicator with fade transition
function hideLoading(elementId, content) {
    const element = document.getElementById(elementId);
    if (element) {
        // Fade out loading spinner
        const spinner = element.querySelector('.loading-spinner');
        if (spinner) {
            spinner.style.opacity = '0';
            setTimeout(() => {
                element.innerHTML = content;
                element.classList.remove('loading-container');
                
                // Fade in the new content
                element.style.opacity = '0';
                setTimeout(() => {
                    element.style.opacity = '1';
                    element.style.transition = 'opacity 0.3s ease';
                }, 50);
            }, 300);
        } else {
            element.innerHTML = content;
        }
    }
}

// Apply dark theme to all Plotly charts
let plotlyThemeApplied = false;

function applyDarkThemeToPlotly() {
    // Prevent multiple applications
    if (plotlyThemeApplied || !window.Plotly) {
        return;
    }
    
    plotlyThemeApplied = true;
    
    const darkThemeConfig = {
        layout: {
            font: { 
                color: '#FFFFFF',
                family: "'Poppins', 'Inter', sans-serif"
            },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            colorway: ['#F87060', 'rgba(248, 112, 96, 0.5)', '#D95C4C', '#102542', '#1C2A3A'],
            xaxis: {
                gridcolor: 'rgba(255,255,255,0.1)',
                zerolinecolor: 'rgba(255,255,255,0.3)',
                tickfont: { color: '#E5E5E5' },
                title: { font: { color: '#FFFFFF' } }
            },
            yaxis: {
                gridcolor: 'rgba(255,255,255,0.1)',
                zerolinecolor: 'rgba(255,255,255,0.3)',
                tickfont: { color: '#E5E5E5' },
                title: { font: { color: '#FFFFFF' } }
            },
            legend: { 
                font: { color: '#FFFFFF' },
                bgcolor: 'rgba(0,0,0,0)',
                bordercolor: 'rgba(255,255,255,0.2)',
                borderwidth: 1
            },
            bargap: 0.15,
            bargroupgap: 0.1,
            title: {
                font: { color: '#FFFFFF', size: 16 }
            },
            annotations: [{
                font: { color: '#FFFFFF' }
            }],
            hoverlabel: {
                bgcolor: '#1C2A3A',
                font: { color: '#FFFFFF' },
                bordercolor: 'rgba(255,255,255,0.2)'
            }
        },
        config: {
            displayModeBar: false
        },
        data: {
            bar: {
                marker: {
                    line: { width: 0 },
                    color: '#F87060'
                },
                textfont: { color: '#FFFFFF' }
            },
            pie: {
                textfont: { color: '#FFFFFF' },
                insidetextfont: { color: '#FFFFFF' },
                outsidetextfont: { color: '#FFFFFF' },
                marker: {
                    line: { width: 1, color: '#1C2A3A' }
                }
            },
            scatter: {
                textfont: { color: '#FFFFFF' }
            }
        }
    };
    
    // Apply to all existing charts
    const chartDivs = document.querySelectorAll('.js-plotly-plot');
    chartDivs.forEach(div => {
        if (div._fullLayout && !div.hasAttribute('data-theme-applied')) {
            div.setAttribute('data-theme-applied', 'true');
            Plotly.relayout(div, darkThemeConfig.layout);
            
            // Update bar colors if present
            if (div._fullData) {
                div._fullData.forEach((trace, i) => {
                    if (trace.type === 'bar' && !trace.marker.color) {
                        Plotly.restyle(div, {'marker.color': darkThemeConfig.data.bar.marker.color}, [i]);
                        // Ensure text is visible
                        Plotly.restyle(div, {'textfont.color': '#FFFFFF'}, [i]);
                    }
                    else if (trace.type === 'pie') {
                        // Ensure pie chart text is visible
                        Plotly.restyle(div, {
                            'textfont.color': '#FFFFFF',
                            'insidetextfont.color': '#FFFFFF',
                            'outsidetextfont.color': '#FFFFFF'
                        }, [i]);
                    }
                });
            }
        }
    });
    
    // Store the config for future charts
    window.darkPlotlyTheme = darkThemeConfig;
    
    // Override the newPlot function to apply dark theme to new charts
    if (!window.plotlyNewPlotOverridden) {
        window.plotlyNewPlotOverridden = true;
        const originalNewPlot = Plotly.newPlot;
        Plotly.newPlot = function() {
            const args = Array.from(arguments);
            if (args.length > 1) {
                // Apply dark theme to layout
                args[1] = Object.assign({}, darkThemeConfig.layout, args[1] || {});
                
                // Apply styling to bar traces if present
                if (args[0] && args[0].length) {
                    args[0].forEach(trace => {
                        if (trace.type === 'bar' && !trace.marker?.color) {
                            trace.marker = Object.assign({}, trace.marker || {}, darkThemeConfig.data.bar.marker);
                            trace.textfont = Object.assign({}, trace.textfont || {}, darkThemeConfig.data.bar.textfont);
                        }
                        else if (trace.type === 'pie') {
                            trace.textfont = Object.assign({}, trace.textfont || {}, darkThemeConfig.data.pie.textfont);
                            trace.insidetextfont = Object.assign({}, trace.insidetextfont || {}, darkThemeConfig.data.pie.insidetextfont);
                            trace.outsidetextfont = Object.assign({}, trace.outsidetextfont || {}, darkThemeConfig.data.pie.outsidetextfont);
                            trace.marker = Object.assign({}, trace.marker || {}, darkThemeConfig.data.pie.marker);
                        }
                    });
                }
            }
            return originalNewPlot.apply(this, args);
        };
    }
    
    // Add text shadow to improve readability for text on light backgrounds (only once)
    if (!window.textShadowApplied) {
        window.textShadowApplied = true;
        setTimeout(() => {
            document.querySelectorAll('.js-plotly-plot text').forEach(textElement => {
                // Only add shadow if not already styled
                if (!textElement.style.textShadow) {
                    textElement.style.textShadow = '0px 0px 3px rgba(0,0,0,0.7)';
                }
            });
        }, 1000);
    }
}

// Function to apply theme to DatePicker components
function applyThemeToDatePickers() {
    // Find all DateRangePicker and SingleDatePicker components
    const datePickerContainers = document.querySelectorAll('.DateRangePicker, .SingleDatePicker');
    
    datePickerContainers.forEach(container => {
        // Add theme class to container
        container.classList.add('themed-date-picker');
        
        // Make the DateRangePicker component take full width
        container.style.width = '100%';
        
        // Find the input wrapper
        const inputWrapper = container.querySelector('.DateRangePickerInput, .SingleDatePickerInput');
        if (inputWrapper) {
            inputWrapper.classList.add('themed-date-picker-input');
            
            // Make sure the DateRangePickerInput takes full width
            inputWrapper.style.width = '100%';
            
            // Adjust the arrow element
            const arrow = inputWrapper.querySelector('.DateRangePickerInput_arrow');
            if (arrow) {
                arrow.innerHTML = '→';
                arrow.style.padding = '0 5px';
            }
        }
        
        // Find the calendar icon
        const calendarIcon = container.querySelector('.DateRangePickerInput_calendarIcon, .SingleDatePickerInput_calendarIcon');
        if (calendarIcon) {
            calendarIcon.classList.add('themed-calendar-icon');
        }
        
        // Find the input fields
        const inputs = container.querySelectorAll('.DateInput_input');
        inputs.forEach(input => {
            input.style.fontSize = '13px';
            input.style.padding = '5px 10px';
        });
        
        // Find the DateInput containers and make them more compact
        const dateInputs = container.querySelectorAll('.DateInput');
        dateInputs.forEach(dateInput => {
            dateInput.style.width = 'auto';
            dateInput.style.minWidth = '85px';
            dateInput.style.padding = '0';
        });
    });
}

// Set up a mutation observer to handle dynamically added DatePickers
let datePickerObserver = null;

function setupDatePickerObserver() {
    // Disconnect existing observer if it exists
    if (datePickerObserver) {
        datePickerObserver.disconnect();
    }
    
    // Create a new observer
    datePickerObserver = new MutationObserver(function(mutations) {
        let shouldApplyTheme = false;
        
        mutations.forEach(function(mutation) {
            if (mutation.addedNodes && mutation.addedNodes.length > 0) {
                // Check if any of the added nodes are DatePickers or contain DatePickers
                mutation.addedNodes.forEach(function(node) {
                    if (node.nodeType === 1) { // Element node
                        // Check if the node itself is a DatePicker
                        if (node.classList && 
                            (node.classList.contains('DateRangePicker') || 
                             node.classList.contains('SingleDatePicker'))) {
                            shouldApplyTheme = true;
                        }
                        
                        // Check if the node contains any DatePickers
                        const datePickersInNode = node.querySelectorAll('.DateRangePicker, .SingleDatePicker');
                        if (datePickersInNode.length > 0) {
                            shouldApplyTheme = true;
                        }
                    }
                });
            }
        });
        
        // Only apply theme once per batch of mutations
        if (shouldApplyTheme) {
            // Debounce the theme application
            clearTimeout(window.datePickerThemeTimeout);
            window.datePickerThemeTimeout = setTimeout(() => {
                applyThemeToDatePickers();
            }, 100);
        }
    });
    
    // Start observing the document body for DOM changes
    datePickerObserver.observe(document.body, {
        childList: true,
        subtree: true
    });
}

// Function to handle DatePicker portal positioning
function handleDatePickerPortal() {
    const portals = document.querySelectorAll('.DateRangePicker_picker__portal, .SingleDatePicker_picker__portal');
    portals.forEach(portal => {
        portal.style.backgroundColor = 'rgba(0, 0, 0, 0.3)';
        portal.style.zIndex = '10000';
    });
}

// Safe initialization of clientside callbacks
if (!window.dash_clientside) {
    window.dash_clientside = {};
}

// Create clientside object if it doesn't exist
if (!window.dash_clientside.clientside) {
    window.dash_clientside.clientside = {};
}

// Add the updateDatePickers function
window.dash_clientside.clientside.updateDatePickers = function() {
    setTimeout(applyThemeToDatePickers, 100);
    return null; // Return null instead of no_update
};

// Initialize on load
loadSavedTheme(); 