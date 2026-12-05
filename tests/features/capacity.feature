Feature: Channel capacity and the three operating modes

  Scenario Outline: Each mode and its noise ceiling
    Then mode <mode> uses <slot> s slots and <guard> s guard, repeated <repetition> times
    And mode <mode> has a full ACK cycle of <cycle> minutes
    And at noise <ceiling> percent the capacity is <capacity> bits per symbol
    And capacity equals the rate of mode <mode> at noise <crossing> percent

    Examples:
      | mode | slot | guard | repetition | cycle | ceiling | capacity | crossing |
      | 1    | 30   | 15    | 1          | 5.25  | 10      | 1.653    | 12.1     |
      | 2    | 60   | 30    | 2          | 19.5  | 25      | 1.011    | 32.1     |
      | 3    | 120  | 60    | 3          | 57.0  | 35      | 0.688    | 41.4     |

  Scenario: At half noise only the acoustic or runner mode remains
    Then at noise 50 percent the capacity is 0.322 bits per symbol
    And that is below the rate of mode 3

  Scenario Outline: A frame at the ceiling of each mode
    Then at the ceiling of <case> a frame is clean <clean> percent of the time
    And a wrong frame is accepted <wrong> percent of the time
    And one delivery takes <minutes> minutes per hop

    Examples:
      | case               | clean | wrong | minutes |
      | M1                 | 53.1  | 0.05  | 10      |
      | M2                 | 32.4  | 0.90  | 59      |
      | M3                 | 21.0  | 2.53  | 243     |
      | M3 symbol-majority | 13.7  | 0.57  | 398     |
