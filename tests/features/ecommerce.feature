Feature: E-Commerce Full Flow

  Scenario: login01 - Successful login
    Given the login page is displayed
    When I enter username
    And I enter password
    And I click login button
    Then home page is displayed #atHome

  Scenario: browse01 - Select product list page
    Given I am on home page #atHome
    When I select a product list page
    Then product list page is displayed #productList

  Scenario: browse03 - View product details from list
    Given I am on product list page #productList
    When I click on a product
    Then product details are displayed #productPage

  Scenario: cart01 - Add product to cart
    Given I am on a product detail page #productPage
    When I select the amount
    And I click the add to cart button
    Then shopping cart page is displayed #shoppingCart

  Scenario: check01 - Successful checkout with new address and new payment
    Given I have added an item to my shopping bag #shoppingCart
    When I click check out button
    And I enter new address
    And I enter new valid payment
    And I confirm valid order
    Then order taken is displayed #orderConfirmed

  Scenario: check03 - Failed checkout with invalid payment
    Given I have added an item to my shopping bag #shoppingCart
    When I click check out button
    And I enter new address
    And I enter new invalid payment
    And I confirm invalid order
    Then invalid payment is displayed #checkoutPage

  Scenario: acc01 - Update payment info
    Given I am on home page #atHome
    When I click account button
    And I update payment
    Then payment updated is displayed #accountPage

  Scenario: acc03 - Check orders
    Given I am on home page #atHome
    When I go to order list page
    Then order list page is displayed #orderList

  Scenario: order01 - View order details
    Given I am on order list page #orderList
    When I click on an order
    Then order details are displayed #orderDetail

  Scenario: logout01 - Logout
    Given I am on home page #atHome
    When I click logout button
    Then login page is displayed
