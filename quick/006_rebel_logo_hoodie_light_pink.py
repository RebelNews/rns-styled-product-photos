"""REBEL Logo Unisex Hoodie: styled photo for the new Light Pink colour.

Light Pink was added in Printful on 8 December 2026. Printful pushed its plain white-background mock-up, so this
colour is the only one on the product without a Rebel News background. This job does that one colour and nothing else:

  * gets Printful's flat front mock-up of Light Pink,
  * places it on the newsdesk background (pinned here; it is also what styled.pick_bg chooses for this colour,
    checked on a preview by eye),
  * swaps it in place for the photo the Light Pink variants point at (media 47128440668294), which keeps the media
    ID, the variant links and the gallery order.

The other five colours, the lead photo and every other product are left alone. The Light Pink back view was already
taken off the product by hand, as asked. Nothing is deleted here.

  6890460250246  REBEL Logo Unisex Hoodie
"""
import flatstyle, styled

PID = '6890460250246'
styled.pick_bg = lambda glab, theme, used: 'newsdesk'
flatstyle.run([PID], minutes=30, only={PID: ['Light Pink']})
