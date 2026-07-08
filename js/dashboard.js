// Dashboard Charts
document.addEventListener('DOMContentLoaded', function() {
    // Exercise type distribution chart
    const exerciseCtx = document.getElementById('exerciseChart').getContext('2d');
    const exerciseChart = new Chart(exerciseCtx, {
        type: 'bar',
        data: {
            labels: ['Push-ups', 'Squats'],
            datasets: [{
                label: 'Number of Sessions',
                data: [12, 8],
                backgroundColor: [
                    'rgba(54, 162, 235, 0.7)',
                    'rgba(75, 192, 192, 0.7)'
                ],
                borderColor: [
                    'rgba(54, 162, 235, 1)',
                    'rgba(75, 192, 192, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: true,
                    text: 'Exercise Sessions by Type'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });

    // Form quality chart
    const formQualityCtx = document.getElementById('formQualityChart').getContext('2d');
    const formQualityChart = new Chart(formQualityCtx, {
        type: 'line',
        data: {
            labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
            datasets: [
                {
                    label: 'Push-ups',
                    data: [65, 70, 78, 85],
                    borderColor: 'rgba(54, 162, 235, 1)',
                    backgroundColor: 'rgba(54, 162, 235, 0.1)',
                    tension: 0.3,
                    fill: true
                },
                {
                    label: 'Squats',
                    data: [60, 65, 68, 72],
                    borderColor: 'rgba(75, 192, 192, 1)',
                    backgroundColor: 'rgba(75, 192, 192, 0.1)',
                    tension: 0.3,
                    fill: true
                }
            ]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'top',
                },
                title: {
                    display: true,
                    text: 'Form Quality Improvement (%)'
                }
            },
            scales: {
                y: {
                    min: 50,
                    max: 100
                }
            }
        }
    });
});