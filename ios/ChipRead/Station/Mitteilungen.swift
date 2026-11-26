// Mitteilungen des Ereignismelders (UserNotifications): Erlaubnis, Anzeigen und Banner auch
// dann, wenn die App gerade offen ist. Was gemeldet wird, entscheidet Ereignismelder.swift.

import Foundation
import UserNotifications

enum Mitteilungen {
    /// Fragt beim ersten Mal nach der Erlaubnis, danach gilt die Einstellung in iOS.
    @discardableResult
    static func erlaubnisAnfragen() async -> Bool {
        let zentrale = UNUserNotificationCenter.current()
        switch await zentrale.notificationSettings().authorizationStatus {
        case .notDetermined:
            return (try? await zentrale.requestAuthorization(options: [.alert, .sound])) ?? false
        case .denied:
            return false
        default:
            return true
        }
    }

    /// true, wenn iOS Mitteilungen der App zulässt (oder noch nicht gefragt hat)
    static func erlaubt() async -> Bool {
        await UNUserNotificationCenter.current().notificationSettings().authorizationStatus != .denied
    }

    static func zeigen(_ meldung: Meldung) {
        let inhalt = UNMutableNotificationContent()
        inhalt.title = meldung.titel
        inhalt.body = meldung.text
        inhalt.sound = .default
        inhalt.threadIdentifier = meldung.gruppe
        let anfrage = UNNotificationRequest(identifier: meldung.kennung, content: inhalt, trigger: nil)
        UNUserNotificationCenter.current().add(anfrage, withCompletionHandler: nil)
    }
}

/// Zeigt Mitteilungen auch als Banner, während die App im Vordergrund ist
final class MitteilungsDelegat: NSObject, UNUserNotificationCenterDelegate {
    static let shared = MitteilungsDelegat()

    func userNotificationCenter(_ center: UNUserNotificationCenter, willPresent notification: UNNotification,
                                withCompletionHandler completionHandler: @escaping (UNNotificationPresentationOptions) -> Void) {
        completionHandler([.banner, .list, .sound])
    }
}
