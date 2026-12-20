# Demo script (about 8 minutes)
Before: `python seed_demo.py 40 --reset` in `backend`, then start Flask and the frontend.

1. **Problem (1 min):** missed deliveries under assigned dates.
2. **Customer (2 min):** register, add products, choose tomorrow, show remaining places, place an order, show the slot's count drop. Order into a full slot to show the refusal.
3. **Dispatcher (2 min):** open Dispatch with the key and tomorrow's date. Show trips, ordered stops, the distance against unoptimised, and the Google Maps link.
4. **Numbers (2 min):** run `python evaluate.py`. Say that missed deliveries use assumed probabilities and that distance savings come from window batching plus route optimisation.
5. **Tests (1 min):** run the four test scripts (`test_routing.py`, `test_grouping.py`, `test_api.py`; the last proves 20 simultaneous orders fill exactly 10 places).
