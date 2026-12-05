Feature: Exhaustive checking of the GF(5) code
  Every error pattern named here is applied to every valid frame. Nothing is sampled.

  Scenario Outline: Detection with two different epoch salts
    Given the epoch salt is <salt>
    Then all <singles> single-symbol errors are detected
    And all <doubles> double-symbol errors are detected
    And all <adjacent> adjacent transpositions are detected
    And all <data_swaps> swaps of two data symbols are detected

    Examples:
      | salt | singles | doubles | adjacent | data_swaps |
      | 0    | 15000   | 150000  | 2500     | 3000       |
      | 2    | 15000   | 150000  | 2500     | 3000       |

  Scenario: Minimum distance and the bounds
    Then the minimum distance is 3
    And the Singleton bound is 3
    And the sphere size 1 + 6 * 4 equals the 25 syndromes

  Scenario: Reading the printed table corrects every single error
    Given the epoch salt is 2
    Then the printed table corrects 15000 of 15000 single-symbol errors

  Scenario: Blind correction turns every double error into a wrong frame
    Then blind correction leaves wrong data after 12000 of 12000 double errors

  Scenario: Draft v2 over Z4 misses some errors
    Then draft v2 misses 1536 of 34560 double errors
    And draft v2 misses 64 of 960 adjacent transpositions
    And draft v2 misses 320 of 1152 swaps of two data symbols
