# Αναφορά μοντέλου: πρόβλεψη λήξης (Decision Tree)

Δεδομένα: `data/synthetic_spoilage.csv` (60000 συνθετικές γραμμές), 48000 για εκπαίδευση και 12000 για έλεγχο.

## Αποτελέσματα στο test set

| Μέτρο | Τιμή |
|---|---|
| Ακριβώς σωστή πρόβλεψη μέρας | 80.2% |
| Σφάλμα το πολύ 1 μέρα | 93.4% |
| Μέσο απόλυτο σφάλμα | 0.31 μέρες |
| Σωστή κατάσταση (χαλασμένο / σύντομα / ασφαλές) | 93.4% |
| Βάθος δέντρου / φύλλα | 12 / 862 |

## Επιλογή βάθους (5-fold cross validation, ακρίβεια)

| max_depth | cv accuracy |
|---|---|
| 4 | 0.716 |
| 6 | 0.746 |
| 8 | 0.775 |
| 10 | 0.794 |
| 12 | 0.798 |
| 14 | 0.800 |
| 16 | 0.801 |
| 18 | 0.801 |
| 20 | 0.801 |
| 24 | 0.801 |

## Πίνακας σύγχυσης κατάστασης (γραμμές: πραγματικό, στήλες: πρόβλεψη)

| | Χαλασμένο (0) | Σύντομα (1-3) | Ασφαλές (4+) |
|---|---|---|---|
| Χαλασμένο (0) | 4021 | 200 | 1 |
| Σύντομα (1-3) | 223 | 2146 | 142 |
| Ασφαλές (4+) | 4 | 218 | 5045 |

## Σημασία χαρακτηριστικών

| Χαρακτηριστικό | Σημασία |
|---|---|
| typical_left | 78.4% |
| temp_c | 9.1% |
| days_in | 6.2% |
| opened | 3.2% |
| food | 2.3% |
| location | 0.6% |

## Τα πρώτα επίπεδα του δέντρου

```
|--- typical_left <= 16.50
|   |--- typical_left <= 0.50
|   |   |--- typical_left <= -0.50
|   |   |   |--- temp_c <= 3.25
|   |   |   |   |--- truncated branch of depth 9
|   |   |   |--- temp_c >  3.25
|   |   |   |   |--- truncated branch of depth 9
|   |   |--- typical_left >  -0.50
|   |   |   |--- temp_c <= 4.25
|   |   |   |   |--- truncated branch of depth 9
|   |   |   |--- temp_c >  4.25
|   |   |   |   |--- truncated branch of depth 9
|   |--- typical_left >  0.50
|   |   |--- typical_left <= 3.50
|   |   |   |--- days_in <= 1.50
|   |   |   |   |--- truncated branch of depth 9
|   |   |   |--- days_in >  1.50
|   |   |   |   |--- truncated branch of depth 9
|   |   |--- typical_left >  3.50
|   |   |   |--- typical_left <= 8.50
|   |   |   |   |--- truncated branch of depth 9
|   |   |   |--- typical_left >  8.50
|   |   |   |   |--- truncated branch of depth 9
|--- typical_left >  16.50
|   |--- food_Αυγά <= 0.50
|   |   |--- class: 15
|   |--- food_Αυγά >  0.50
|   |   |--- temp_c <= 5.75
|   |   |   |--- temp_c <= 3.25
|   |   |   |   |--- truncated branch of depth 4
|   |   |   |--- temp_c >  3.25
|   |   |   |   |--- truncated branch of depth 6
|   |   |--- temp_c >  5.75
|   |   |   |--- temp_c <= 7.75
|   |   |   |   |--- truncated branch of depth 8
|   |   |   |--- temp_c >  7.75
|   |   |   |   |--- truncated branch of depth 6
```
