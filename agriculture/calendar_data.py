"""Starter seasonal calendar for common Malawian crops.

Used as fallback content when no admin-managed CropCalendarEntry rows
exist yet, and by the seed command. District entries in the database
always take precedence for display history; these national-level
activities are general guidance for the usual October-April rain
season and must be adapted to local conditions and extension advice.
"""

# (crop name, activity, start month, end month, notes)
STARTER_CALENDAR = [
    ('Maize', 'Land preparation', 9, 11, 'Clear and prepare land before the rains; plant early when rains are established.'),
    ('Maize', 'Planting', 11, 12, 'Plant with the first sustained rains; use certified seed where available.'),
    ('Maize', 'Weeding and top dressing', 12, 2, 'Weed early to reduce competition; apply basal/top-dress fertiliser as advised locally.'),
    ('Maize', 'Harvest', 4, 6, 'Harvest when cobs are dry; dry grain well before storage.'),
    ('Groundnut', 'Planting', 10, 11, 'Plant at the onset of rains in well-drained soil.'),
    ('Groundnut', 'Harvest', 2, 4, 'Lift when most pods are mature; dry pods before shelling.'),
    ('Common bean', 'Planting (first season)', 10, 11, 'Plant early in the rainy season.'),
    ('Common bean', 'Planting (second season)', 2, 3, 'Where residual moisture or irrigation allows, a second bean crop is possible.'),
    ('Common bean', 'Harvest', 1, 2, 'Pick mature pods promptly and dry seed well.'),
    ('Cassava', 'Planting', 10, 12, 'Use clean, mature stem cuttings from healthy plants.'),
    ('Cassava', 'Harvest', 6, 8, 'Roots can be harvested from about 12 months; process bitter varieties safely.'),
    ('Sweet potato', 'Planting', 10, 11, 'Plant vine cuttings with the rains.'),
    ('Sweet potato', 'Harvest', 2, 5, 'Lift roots when vines yellow; cure before storage.'),
    ('Tomato', 'Nursery raising', 6, 8, 'Raise seedlings in a protected nursery bed.'),
    ('Tomato', 'Transplanting', 8, 9, 'Transplant healthy seedlings; mulch to conserve moisture.'),
    ('Tomato', 'Harvest', 10, 12, 'Pick ripe fruit regularly.'),
    ('Soybean', 'Planting', 11, 12, 'Plant after established rains; use inoculant where available.'),
    ('Soybean', 'Harvest', 4, 5, 'Harvest when pods brown; thresh and dry seed carefully.'),
    ('Rice', 'Nursery and planting', 11, 12, 'Raise nursery seedlings, then transplant into flooded paddies.'),
    ('Rice', 'Harvest', 4, 6, 'Harvest when grains turn golden; dry before milling.'),
    ('Irish potato', 'Planting', 4, 6, 'Cool-season planting under irrigation or residual moisture.'),
    ('Irish potato', 'Harvest', 8, 10, 'Harvest after haulms die back; cure tubers in shade.'),
    ('Onion', 'Planting', 4, 6, 'Transplant seedlings at the start of the cool, dry season.'),
    ('Onion', 'Harvest', 9, 11, 'Lift when tops fall over naturally; dry bulbs well.'),
    ('Sunflower', 'Planting', 11, 12, 'Plant with established rains.'),
    ('Sunflower', 'Harvest', 3, 5, 'Harvest when heads turn brown and seeds are hard.'),
    ('Banana', 'Planting', 11, 12, 'Plant suckers with the rains; mulch heavily.'),
    ('Banana', 'Harvest', 1, 12, 'Bunches mature year-round; harvest when fruits are full.'),
]


def month_is_active(month, start_month, end_month):
    """True if `month` falls in start..end inclusive, wrapping the year
    end (e.g. November-February) when end < start."""
    if start_month <= end_month:
        return start_month <= month <= end_month
    return month >= start_month or month <= end_month


def months_label(start_month, end_month):
    import calendar
    start = calendar.month_name[start_month]
    end = calendar.month_name[end_month]
    return start if start_month == end_month else f'{start} – {end}'
