import ephem
from datetime import datetime, timezone

class AstroLogic:
    @staticmethod
    def get_lunar_phase():
        """
        Calculates the current lunar phase.
        Returns: String (New Moon, Full Moon, Waxing, Waning)
        """
        now = ephem.now()
        prev_new = ephem.previous_new_moon(now)
        next_new = ephem.next_new_moon(now)
        
        # Current progress through the cycle (0 to 1)
        cycle_progress = (now - prev_new) / (next_new - prev_new)
        
        if cycle_progress < 0.05 or cycle_progress > 0.95:
            return "New Moon"
        if 0.45 < cycle_progress < 0.55:
            return "Full Moon"
        if cycle_progress < 0.5:
            return "Waxing"
        return "Waning"

    @staticmethod
    def is_mercury_retrograde():
        """
        Checks if Mercury is currently in retrograde.
        Simplified check based on Right Ascension (RA) changes.
        """
        m = ephem.Mercury()
        t1 = ephem.now()
        t2 = t1 + 0.04 # Approx 1 hour ahead
        
        m.compute(t1)
        ra1 = m.ra
        m.compute(t2)
        ra2 = m.ra
        
        # Retrograde occurs when RA decreases relative to the fixed stars
        # This is a simplified proxy for geocentric retrograde motion
        return ra2 < ra1

    @staticmethod
    def get_astro_summary():
        """
        Returns a dictionary of astronomical metrics.
        """
        return {
            "lunar_phase": AstroLogic.get_lunar_phase(),
            "mercury_retrograde": AstroLogic.is_mercury_retrograde()
        }
