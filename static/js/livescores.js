// Live Scores JavaScript
class LiveScoresManager {
    constructor() {
        this.autoRefresh = true;
        this.refreshInterval = 15000; // 15 seconds
        this.refreshTimer = null;
        this.init();
    }

    init() {
        this.startAutoRefresh();
        this.attachEventListeners();
    }

    startAutoRefresh() {
        if (this.autoRefresh) {
            this.refreshTimer = setInterval(() => {
                this.refreshScores();
            }, this.refreshInterval);
        }
    }

    stopAutoRefresh() {
        if (this.refreshTimer) {
            clearInterval(this.refreshTimer);
            this.refreshTimer = null;
        }
    }

    async refreshScores() {
        try {
            const response = await fetch('/api/live-scores/');
            const data = await response.json();

            if (data.matches) {
                this.updateScores(data.matches);
            }
        } catch (error) {
            console.error('Error refreshing scores:', error);
        }
    }

    updateScores(matches) {
        matches.forEach(match => {
            const matchCard = document.querySelector(`[data-match-id="${match.id}"]`);
            if (matchCard) {
                const homeScore = matchCard.querySelector('.home-score');
                const awayScore = matchCard.querySelector('.away-score');
                const minute = matchCard.querySelector('.match-minute');

                if (homeScore && homeScore.textContent !== match.home_score.toString()) {
                    homeScore.textContent = match.home_score;
                    this.flashElement(homeScore);
                }

                if (awayScore && awayScore.textContent !== match.away_score.toString()) {
                    awayScore.textContent = match.away_score;
                    this.flashElement(awayScore);
                }

                if (minute && match.minute) {
                    minute.textContent = match.minute + "'";
                }
            }
        });
    }

    flashElement(element) {
        element.classList.add('score-update');
        setTimeout(() => {
            element.classList.remove('score-update');
        }, 1000);
    }

    attachEventListeners() {
        // Manual refresh button
        const refreshBtn = document.getElementById('refresh-scores');
        if (refreshBtn) {
            refreshBtn.addEventListener('click', () => {
                this.refreshScores();
                this.showRefreshNotification();
            });
        }

        // Filter handlers
        const sportFilter = document.getElementById('sport-filter');
        const tournamentFilter = document.getElementById('tournament-filter');

        if (sportFilter) {
            sportFilter.addEventListener('change', () => this.applyFilters());
        }

        if (tournamentFilter) {
            tournamentFilter.addEventListener('change', () => this.applyFilters());
        }
    }

    applyFilters() {
        const sport = document.getElementById('sport-filter')?.value;
        const tournament = document.getElementById('tournament-filter')?.value;

        const matches = document.querySelectorAll('[data-match-id]');

        matches.forEach(match => {
            let show = true;

            if (sport && sport !== 'all') {
                const matchSport = match.dataset.sport;
                if (matchSport && matchSport !== sport) {
                    show = false;
                }
            }

            if (tournament && tournament !== 'all') {
                const matchTournament = match.dataset.tournament;
                if (matchTournament && matchTournament !== tournament) {
                    show = false;
                }
            }

            match.style.display = show ? 'block' : 'none';
        });
    }

    showRefreshNotification() {
        if (window.showToast) {
            window.showToast('Scores refreshed!', 'success');
        }
    }
}

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', function() {
    window.liveScoresManager = new LiveScoresManager();
});

// Clean up on page unload
window.addEventListener('beforeunload', () => {
    if (window.liveScoresManager) {
        window.liveScoresManager.stopAutoRefresh();
    }
});
