package week_01;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComponent;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/**
 * Lop nen dung chung cho 6 form ma hoa co dien (Caesar, Vigenere, Rail Fence,
 * Playfair, Transposition, Autokey) - tuong duong viec "Refactor Copy frm_Caesar".
 */
public abstract class CipherFormBase extends JFrame {

    protected final JLabel jLabel1 = new JLabel();
    protected final JTextArea txt_plaintext = new JTextArea(3, 44);
    protected final JTextField txt_key = new JTextField(14);
    protected final JLabel jLabel4 = new JLabel();
    protected final JTextArea txt_ciphertext = new JTextArea(3, 44);
    protected final JButton btn_encrypt = new JButton("Encrypt");
    protected final JButton btn_decrypt = new JButton("Decrypt");
    protected final JButton btn_open = new JButton("Open Ciphertext File");
    protected final JButton btn_save = new JButton("Save Ciphertext File");
    protected final JLabel lbl_status = new JLabel("Sẵn sàng.");

    protected CipherFormBase(String title, String titleText, String keyDefault, String keyHint) {
        setTitle(title);
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        jLabel1.setText(titleText);
        jLabel1.setFont(new Font("Segoe UI", Font.BOLD, 18));
        txt_key.setText(keyDefault);
        jLabel4.setText(keyHint);
        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        txt_ciphertext.setLineWrap(true);
        txt_ciphertext.setWrapStyleWord(true);
    }

    /** Goi trong constructor cua lop con sau khi da khoi tao them dieu khien rieng. */
    protected final void init() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 5, 5, 5);
        g.anchor = GridBagConstraints.WEST;
        g.fill = GridBagConstraints.HORIZONTAL;
        int row = 0;

        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(jLabel1, g);
        row++;

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Plaintext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp1 = new JScrollPane(txt_plaintext);
        sp1.setPreferredSize(new Dimension(560, 70));
        root.add(sp1, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Key:"), g);
        JPanel keyPanel = new JPanel(new GridBagLayout());
        GridBagConstraints kg = new GridBagConstraints();
        kg.insets = new Insets(0, 0, 0, 10);
        kg.gridx = 0; txt_key.setPreferredSize(new Dimension(150, 28)); keyPanel.add(txt_key, kg);
        kg.gridx = 1; kg.weightx = 1; kg.fill = GridBagConstraints.HORIZONTAL; keyPanel.add(jLabel4, kg);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(keyPanel, g);
        row++;

        JComponent extra = extraComponent();
        if (extra != null) {
            g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
            root.add(extra, g);
            g.gridwidth = 1;
            row++;
        }

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Ciphertext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp2 = new JScrollPane(txt_ciphertext);
        sp2.setPreferredSize(new Dimension(560, 70));
        root.add(sp2, g);
        row++;

        JPanel buttons = new JPanel();
        buttons.add(btn_encrypt);
        buttons.add(btn_decrypt);
        buttons.add(btn_open);
        buttons.add(btn_save);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        g.fill = GridBagConstraints.NONE; g.anchor = GridBagConstraints.CENTER;
        root.add(buttons, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(lbl_status, g);

        btn_encrypt.addActionListener(e -> encryptAction());
        btn_decrypt.addActionListener(e -> decryptAction());
        btn_open.addActionListener(e -> openAction());
        btn_save.addActionListener(e -> saveAction());

        setContentPane(root);
        pack();
        setLocationRelativeTo(null);
    }

    protected JComponent extraComponent() {
        return null;
    }

    protected abstract void encryptAction();

    protected abstract void decryptAction();

    protected abstract String saveName();

    protected void openAction() {
        String path = FileTextIO.openText(this, txt_ciphertext);
        if (path != null) {
            lbl_status.setText("Đã mở tệp: " + path);
        }
    }

    protected void saveAction() {
        String path = FileTextIO.saveText(this, txt_ciphertext, saveName());
        if (path != null) {
            lbl_status.setText("Đã lưu tệp: " + path);
        }
    }

    protected void error(String message, String title) {
        JOptionPane.showMessageDialog(this, message, title, JOptionPane.ERROR_MESSAGE);
    }
}
