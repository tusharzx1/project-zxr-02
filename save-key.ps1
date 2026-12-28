Add-Type -AssemblyName System.Windows.Forms
$form=New-Object Windows.Forms.Form
$form.Text='ZXR02 secure token import'
$form.Width=440
$form.Height=145
$box=New-Object Windows.Forms.TextBox
$box.UseSystemPasswordChar=$true
$box.Width=380
$box.Location=New-Object Drawing.Point(15,12)
$button=New-Object Windows.Forms.Button
$button.Text='Save encrypted token locally'
$button.Width=260
$button.Location=New-Object Drawing.Point(15,50)
$button.Add_Click({
 if($box.Text.Length -lt 16){return}
 $dir=Join-Path $env:LOCALAPPDATA 'ZXR02'
 New-Item -ItemType Directory -Force $dir | Out-Null
 ConvertTo-SecureString -String $box.Text.Trim() -AsPlainText -Force | ConvertFrom-SecureString | Set-Content (Join-Path $dir 'cw.dpapi')
 $box.Clear()
 $form.Close()
})
$form.Controls.AddRange(@($box,$button))
$form.Add_Shown({$box.Focus()})
$form.ShowDialog()|Out-Null
