/* TérangaOS — diaporama de l'installateur (généré par
   tools/branding/diaporama_calamares.py) */
import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 12000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-1.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }

    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-2.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }

    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-3.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }

    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-4.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }

    Slide {
        Image {
            anchors.fill: parent
            source: "diapo-5.png"
            fillMode: Image.PreserveAspectFit
            smooth: true
        }
    }

    function onActivate() { }
    function onLeave() { }
}
