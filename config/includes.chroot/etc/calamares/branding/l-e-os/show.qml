import QtQuick 2.6;
import calamares.slideshow 1.0;

Presentation {
    id: presentation
    width: 800
    height: 400

    function onActivate() {
        console.log("L-E-OS installer slideshow activated");
        presentation.currentSlide = 0;
    }

    function onLeave() {
        console.log("L-E-OS installer slideshow paused");
    }

    Timer {
        interval: 7500
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    // Slide 1: Welcome
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1726"

            Column {
                anchors.centerIn: parent
                spacing: 14

                Image {
                    source: "logo.png"
                    width: 96
                    height: 96
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Installing L-E-OS 1.2"
                    color: "#eff0f1"
                    font.pixelSize: 24
                    font.bold: true
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Low-End Operating System  •  Debian 13 (trixie) amd64"
                    color: "#3daee9"
                    font.pixelSize: 13
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }

            Rectangle {
                anchors.bottom: parent.bottom
                anchors.left: parent.left
                anchors.right: parent.right
                height: 3
                color: "#3daee9"
            }
        }
    }

    // Slide 2: Hardware / 1 GB RAM + 4-5 GB ROM
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1726"

            Image {
                anchors.fill: parent
                source: "slide-hardware.png"
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    // Slide 3: Desktop & Theme
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1726"

            Image {
                anchors.fill: parent
                source: "slide-desktop.png"
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    // Slide 4: Browsers & Tools
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1726"

            Image {
                anchors.fill: parent
                source: "slide-tools.png"
                fillMode: Image.PreserveAspectFit
            }
        }
    }

    // Slide 5: Open Source & Tips
    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0e1726"

            Column {
                anchors.centerIn: parent
                spacing: 12

                Image {
                    source: "logo.png"
                    width: 72
                    height: 72
                    fillMode: Image.PreserveAspectFit
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Open-Source & Ready"
                    color: "#eff0f1"
                    font.pixelSize: 22
                    font.bold: true
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "Tip: On 1 GB RAM PCs, keep one GUI browser open at a time."
                    color: "#94a9c2"
                    font.pixelSize: 13
                    anchors.horizontalCenter: parent.horizontalCenter
                }

                Text {
                    text: "MIT License  •  github.com/ahmed153amer/l-e-os"
                    color: "#3daee9"
                    font.pixelSize: 12
                    anchors.horizontalCenter: parent.horizontalCenter
                }
            }

            Rectangle {
                anchors.bottom: parent.bottom
                anchors.left: parent.left
                anchors.right: parent.right
                height: 3
                color: "#3daee9"
            }
        }
    }
}
