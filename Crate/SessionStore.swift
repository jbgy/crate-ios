import Foundation
import Security

/// Minimal Keychain wrapper for the single stored Crate credential.
struct KeychainStore: Sendable {
    static let shared = KeychainStore()

    private let service = "com.jbugel.crate"

    func string(forKey key: String) -> String? {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: key,
            kSecReturnData as String: true,
            kSecMatchLimit as String: kSecMatchLimitOne,
        ]
        var item: CFTypeRef?
        let status = SecItemCopyMatching(query as CFDictionary, &item)
        guard status == errSecSuccess, let data = item as? Data else { return nil }
        return String(data: data, encoding: .utf8)
    }

    func set(_ value: String, forKey key: String) throws {
        let data = Data(value.utf8)
        let base: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: key,
        ]
        let status = SecItemCopyMatching(base as CFDictionary, nil)
        if status == errSecSuccess {
            let attributes: [String: Any] = [kSecValueData as String: data]
            let update = SecItemUpdate(base as CFDictionary, attributes as CFDictionary)
            if update != errSecSuccess {
                throw NSError(domain: NSOSStatusErrorDomain, code: Int(update))
            }
        } else {
            var add = base
            add[kSecValueData as String] = data
            add[kSecAttrAccessible as String] = kSecAttrAccessibleAfterFirstUnlock
            let insert = SecItemAdd(add as CFDictionary, nil)
            if insert != errSecSuccess {
                throw NSError(domain: NSOSStatusErrorDomain, code: Int(insert))
            }
        }
    }

    func removeValue(forKey key: String) throws {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: service,
            kSecAttrAccount as String: key,
        ]
        let status = SecItemDelete(query as CFDictionary)
        if status != errSecSuccess && status != errSecItemNotFound {
            throw NSError(domain: NSOSStatusErrorDomain, code: Int(status))
        }
    }
}

/// Persists the server address, login method and credentials so the app opens
/// straight into the connected library on every launch.
///
/// Non-secret values (address, auth mode, username) live in UserDefaults; the
/// API key and session cookie live in the iOS Keychain.
struct SessionStore: Sendable {
    static let shared = SessionStore()

    private let urlKey = "crate.serverURL"
    private let modeKey = "crate.authMode"
    private let usernameKey = "crate.username"
    private let siteNameKey = "crate.siteName"
    private let keychainKey = "crate.credential"

    enum Mode: String, Sendable {
        case apiKey
        case session
    }

    var serverURL: String? {
        get { UserDefaults.standard.string(forKey: urlKey) }
        nonmutating set {
            if let newValue { UserDefaults.standard.set(newValue, forKey: urlKey) }
            else { UserDefaults.standard.removeObject(forKey: urlKey) }
        }
    }

    var mode: Mode? {
        get { UserDefaults.standard.string(forKey: modeKey).flatMap(Mode.init(rawValue:)) }
        nonmutating set {
            if let newValue { UserDefaults.standard.set(newValue.rawValue, forKey: modeKey) }
            else { UserDefaults.standard.removeObject(forKey: modeKey) }
        }
    }

    var username: String? {
        get { UserDefaults.standard.string(forKey: usernameKey) }
        nonmutating set {
            if let newValue { UserDefaults.standard.set(newValue, forKey: usernameKey) }
            else { UserDefaults.standard.removeObject(forKey: usernameKey) }
        }
    }

    var lastSiteName: String? {
        get { UserDefaults.standard.string(forKey: siteNameKey) }
        nonmutating set {
            if let newValue { UserDefaults.standard.set(newValue, forKey: siteNameKey) }
            else { UserDefaults.standard.removeObject(forKey: siteNameKey) }
        }
    }

    private func secret(_ key: String) -> String? {
        guard let value = KeychainStore.shared.string(forKey: key), !value.isEmpty else { return nil }
        return value
    }

    private func setSecret(_ value: String?, forKey key: String) {
        do {
            if let value, !value.isEmpty {
                try KeychainStore.shared.set(value, forKey: key)
            } else {
                try KeychainStore.shared.removeValue(forKey: key)
            }
        } catch {
            // If secure storage is unavailable the user can still sign in for
            // this run; the app simply asks again next launch.
        }
    }

    /// The stored credential for the persisted mode, if any.
    var credential: Credential {
        guard let mode, let secret = secret(keychainKey) else { return .none }
        switch mode {
        case .apiKey: return .apiKey(secret)
        case .session: return .session(secret)
        }
    }

    func saveAPIKey(_ key: String, serverURL: String) {
        self.serverURL = serverURL
        self.mode = .apiKey
        username = nil
        setSecret(key, forKey: keychainKey)
    }

    func saveSession(cookie: String, serverURL: String, username: String?) {
        self.serverURL = serverURL
        self.mode = .session
        self.username = username
        setSecret(cookie, forKey: keychainKey)
    }

    func updateSessionCookie(_ cookie: String) {
        setSecret(cookie, forKey: keychainKey)
    }

    /// Forgets the credential and server so the next launch starts fresh.
    func clear() {
        serverURL = nil
        mode = nil
        username = nil
        setSecret(nil, forKey: keychainKey)
    }

    /// Forgets only the credential, keeping the server address as a default.
    func clearCredential() {
        mode = nil
        setSecret(nil, forKey: keychainKey)
    }

    var hasSavedLogin: Bool {
        serverURL != nil && credential != .none
    }
}
