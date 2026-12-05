Feature: The Damm clerk procedure for paper ledgers

  Scenario: The clerk appends a check digit to 572
    When the clerk works through 572 starting at row 0
    Then the cells read are 9 7 4
    And the record is 5724

  Scenario: A correct record ends on zero
    Then the record 5724 passes the check

  Scenario Outline: A copying mistake makes the record fail
    Then the record <record> fails the check

    Examples:
      | record |
      | 5924   |
      | 7524   |
      | 5742   |
      | 5723   |

  Scenario: Every single error and every adjacent swap fails
    Then 36000 of 36000 single-digit errors are detected
    And 2700 of 2700 adjacent swaps are detected

  Scenario: Phonetic confusions
    Then the confusions 13 and 30 up to 19 and 90 are all detected
    And the confusion 12 and 20 is not always detected

  Scenario: ISBN-13 and EAN-13 compared
    Then the EAN-13 check misses 10 of the 90 adjacent transpositions of two different digits
