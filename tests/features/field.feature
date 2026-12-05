Feature: Fuel, water clock, optics and staffing

  Scenario: Fuel for fourteen days
    Then three hearths at 0.4 kg per hour burn 403.2 kg in 14 days
    And a pilot brazier at 0.25 kg per hour burns 84 kg
    And the pilot plan with 141 kg of bundles needs 225 kg
    And the saving is 44 percent
    And the brazier alone saves 79 percent

  Scenario: The constant-head water clock
    When the orifice is 1.5 mm and the head is 25 cm
    Then the jet speed is 2.21 m/s
    And the flow is 8.59 L/h

  Scenario Outline: Reynolds number at four temperatures
    When the orifice is 1.5 mm and the head is 25 cm
    Then the Reynolds number at <celsius> C is <reynolds>

    Examples:
      | celsius | reynolds |
      | 0       | 1854     |
      | 10      | 2544     |
      | 20      | 3315     |
      | 30      | 4163     |

  Scenario: The flow is turbulent except near freezing
    When the orifice is 1.5 mm and the head is 25 cm
    Then the Reynolds number at 0 C is below 2000
    And the Reynolds number at 10 C is above 2000

  Scenario Outline: Curvature of the Earth over a hop
    Then a hop of <km> km has a midpoint bulge of <bulge> m

    Examples:
      | km | bulge |
      | 8  | 1.26  |
      | 12 | 2.83  |
      | 14 | 3.85  |
      | 20 | 7.85  |

  Scenario: Hearths seen from 14 km
    Then hearths 4 m apart subtend 0.98 arcminutes at 14 km
    And hearths 6 m apart subtend 1.47 arcminutes at 14 km
    And a 10 times scope shows 9.8 to 14.7 arcminutes
    And a 30 times scope shows 29.5 to 44.2 arcminutes

  Scenario: Watch staffing
    Then two observers on three 8-hour watches need 6 people
    And three observers on three 8-hour watches need 9 people
    And a resilient crew is 8 people for two observers and 12 for three
